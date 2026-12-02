"""Giới hạn tần suất request (RR-7 / RT-010) — tự viết, không thêm dependency.

- ``SlidingWindowLimiter``: cửa sổ trượt thuần (key → deque timestamp), ``clock`` tiêm được để test.
- ``RateLimitMiddleware``: ASGI middleware, hai bucket:
    * ``llm``     — ``POST /chat`` và ``/api/v1/*`` (gọi LLM, đắt) → ngưỡng chặt;
    * ``default`` — các route còn lại → ngưỡng lỏng.
  Bỏ qua ``/health``, ``/docs``, ``/openapi.json``, ``/redoc`` và ``OPTIONS`` (CORS preflight).

Khoá đếm: Bearer token (chỉ băm, KHÔNG lưu/log token) nếu có, không thì IP của client.

GIỚI HẠN ĐÃ BIẾT: bộ đếm nằm trong RAM của từng process. Chạy nhiều worker/instance thì mỗi
process đếm riêng → cần Redis (hoặc rate-limit ở gateway). Đủ cho Demo/Pilot một instance.
Token giả không qua xác thực vẫn tạo ra khoá riêng; các khoá rỗng được dọn định kỳ nên bộ nhớ không phình mãi.
"""

from __future__ import annotations

import hashlib
import math
import threading
import time
from collections import deque
from collections.abc import Callable

from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Receive, Scope, Send

WINDOW_SECONDS = 60.0

EXEMPT_PATHS = frozenset({"/health", "/docs", "/openapi.json", "/redoc", "/docs/oauth2-redirect"})


class SlidingWindowLimiter:
    """Cho tối đa ``limit`` lần gọi trong mỗi ``window_s`` giây, theo từng key."""

    def __init__(
        self,
        window_s: float = WINDOW_SECONDS,
        clock: Callable[[], float] = time.monotonic,
        sweep_every_s: float = 60.0,
    ):
        self.window_s = window_s
        self._clock = clock
        self._sweep_every_s = sweep_every_s
        self._hits: dict[str, deque[float]] = {}
        self._lock = threading.Lock()
        self._last_sweep = clock()

    def hit(self, key: str, limit: int) -> tuple[bool, int]:
        """Ghi nhận một lần gọi. Trả ``(được_phép, retry_after_giây)``; request bị từ chối KHÔNG được tính."""
        with self._lock:
            now = self._clock()
            self._sweep(now)
            dq = self._hits.setdefault(key, deque())
            cutoff = now - self.window_s
            while dq and dq[0] <= cutoff:
                dq.popleft()
            if len(dq) >= limit:
                return False, max(1, math.ceil(dq[0] + self.window_s - now))
            dq.append(now)
            return True, 0

    def _sweep(self, now: float) -> None:
        if now - self._last_sweep < self._sweep_every_s:
            return
        self._last_sweep = now
        cutoff = now - self.window_s
        for k in [k for k, dq in self._hits.items() if not dq or dq[-1] <= cutoff]:
            del self._hits[k]

    def reset(self) -> None:
        """Xoá toàn bộ bộ đếm (dùng cho script đo/test, không dùng trong luồng request)."""
        with self._lock:
            self._hits.clear()

    def __len__(self) -> int:
        return len(self._hits)


def client_key(scope: Scope) -> str:
    """Bearer token (chỉ giữ băm 8 ký tự) nếu có, không thì IP client."""
    for name, value in scope.get("headers", []):
        if name == b"authorization":
            parts = value.decode("latin-1").split(None, 1)
            if len(parts) == 2 and parts[0].lower() == "bearer" and parts[1].strip():
                return "tok:" + hashlib.sha256(parts[1].strip().encode()).hexdigest()[:8]
            break
    client = scope.get("client")
    return "ip:" + (client[0] if client else "unknown")


def bucket_for(method: str, path: str) -> str:
    if (method == "POST" and path.rstrip("/") == "/chat") or path == "/api/v1" or path.startswith("/api/v1/"):
        return "llm"
    return "default"


class RateLimitMiddleware:
    def __init__(
        self,
        app: ASGIApp,
        chat_per_min: int = 20,
        default_per_min: int = 120,
        limiter: SlidingWindowLimiter | None = None,
    ):
        self.app = app
        self.limits = {"llm": chat_per_min, "default": default_per_min}
        # `is None` chứ không phải `or`: limiter rỗng có __len__ == 0 nên falsy.
        self.limiter = SlidingWindowLimiter() if limiter is None else limiter

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http" or scope["method"] == "OPTIONS" or scope["path"] in EXEMPT_PATHS:
            await self.app(scope, receive, send)
            return
        bucket = bucket_for(scope["method"], scope["path"])
        allowed, retry_after = self.limiter.hit(f"{bucket}|{client_key(scope)}", self.limits[bucket])
        if allowed:
            await self.app(scope, receive, send)
            return
        response = JSONResponse(
            {"detail": f"Bạn gửi quá nhiều yêu cầu. Vui lòng thử lại sau {retry_after} giây."},
            status_code=429,
            headers={"Retry-After": str(retry_after)},
        )
        await response(scope, receive, send)
