"""Rate-limit (RR-7 / RT-010): limiter thuần + middleware trên app nhỏ dựng riêng (không đụng DB/LLM)."""

import pytest
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from httpx import ASGITransport, AsyncClient

from src.api.rate_limit import RateLimitMiddleware, SlidingWindowLimiter, bucket_for, client_key


class FakeClock:
    def __init__(self):
        self.t = 1000.0

    def __call__(self) -> float:
        return self.t

    def advance(self, s: float) -> None:
        self.t += s


# ---------- SlidingWindowLimiter ----------


def test_limiter_allows_up_to_limit_then_blocks():
    clock = FakeClock()
    lim = SlidingWindowLimiter(window_s=60, clock=clock)
    assert all(lim.hit("a", 3)[0] for _ in range(3))
    ok, retry = lim.hit("a", 3)
    assert not ok and retry == 60


def test_limiter_keys_are_independent():
    lim = SlidingWindowLimiter(clock=FakeClock())
    for _ in range(3):
        lim.hit("a", 3)
    assert not lim.hit("a", 3)[0]
    assert lim.hit("b", 3)[0]


def test_limiter_window_slides_and_retry_after_counts_down():
    clock = FakeClock()
    lim = SlidingWindowLimiter(window_s=60, clock=clock)
    lim.hit("a", 2)  # t=0
    clock.advance(30)
    lim.hit("a", 2)  # t=30
    clock.advance(10)
    ok, retry = lim.hit("a", 2)  # t=40: đầy; mốc cũ nhất (t=0) hết hạn sau 20s
    assert not ok and retry == 20
    clock.advance(20)  # t=60: mốc t=0 rời cửa sổ, mốc t=30 còn
    assert lim.hit("a", 2)[0]
    assert not lim.hit("a", 2)[0]


def test_limiter_rejected_hits_are_not_counted():
    clock = FakeClock()
    lim = SlidingWindowLimiter(window_s=60, clock=clock)
    lim.hit("a", 1)
    for _ in range(10):
        assert not lim.hit("a", 1)[0]
    clock.advance(60)
    assert lim.hit("a", 1)[0]  # bị từ chối nhiều lần cũng không kéo dài thời gian khoá


def test_limiter_sweeps_idle_keys():
    clock = FakeClock()
    lim = SlidingWindowLimiter(window_s=60, clock=clock, sweep_every_s=60)
    for i in range(100):
        lim.hit(f"k{i}", 5)
    assert len(lim) == 100
    clock.advance(121)
    lim.hit("fresh", 5)
    assert len(lim) == 1


# ---------- helpers ----------


def test_client_key_hashes_token_and_never_contains_it():
    scope = {"headers": [(b"authorization", b"Bearer secret-token-123")], "client": ("1.2.3.4", 5)}
    key = client_key(scope)
    assert key.startswith("tok:") and "secret" not in key and len(key) == len("tok:") + 8
    assert client_key({"headers": [], "client": ("1.2.3.4", 5)}) == "ip:1.2.3.4"
    assert client_key({"headers": [(b"authorization", b"Basic abc")], "client": ("9.9.9.9", 5)}) == "ip:9.9.9.9"
    assert client_key({"headers": []}) == "ip:unknown"


@pytest.mark.parametrize(
    "method,path,bucket",
    [
        ("POST", "/chat", "llm"),
        ("GET", "/chat", "default"),
        ("POST", "/api/v1/chat", "llm"),
        ("GET", "/api/v1/anything", "llm"),
        ("GET", "/children", "default"),
        ("POST", "/children/1/measurements", "default"),
    ],
)
def test_bucket_for(method, path, bucket):
    assert bucket_for(method, path) == bucket


# ---------- middleware ----------


def _make_app(clock: FakeClock, chat=20, default=120) -> FastAPI:
    app = FastAPI()
    app.add_middleware(
        RateLimitMiddleware,
        chat_per_min=chat,
        default_per_min=default,
        limiter=SlidingWindowLimiter(clock=clock),
    )
    app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:3000"], allow_methods=["*"], allow_headers=["*"])

    @app.post("/chat")
    async def chat_route():
        return {"ok": True}

    @app.get("/children")
    async def children_route():
        return {"ok": True}

    @app.get("/health")
    async def health_route():
        return {"status": "ok"}

    return app


def _client(app: FastAPI) -> AsyncClient:
    return AsyncClient(transport=ASGITransport(app=app), base_url="http://test")


def _bearer(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


async def test_chat_21st_request_is_429_with_retry_after_then_recovers():
    clock = FakeClock()
    async with _client(_make_app(clock)) as c:
        for _ in range(20):
            assert (await c.post("/chat", headers=_bearer("t1"))).status_code == 200
        r = await c.post("/chat", headers=_bearer("t1"))
        assert r.status_code == 429
        assert r.headers["retry-after"] == "60"
        assert "quá nhiều yêu cầu" in r.json()["detail"] and "60 giây" in r.json()["detail"]
        clock.advance(60)
        assert (await c.post("/chat", headers=_bearer("t1"))).status_code == 200


async def test_other_token_not_affected():
    async with _client(_make_app(FakeClock(), chat=2)) as c:
        for _ in range(2):
            await c.post("/chat", headers=_bearer("t1"))
        assert (await c.post("/chat", headers=_bearer("t1"))).status_code == 429
        assert (await c.post("/chat", headers=_bearer("t2"))).status_code == 200


async def test_without_token_keyed_by_ip():
    async with _client(_make_app(FakeClock(), chat=1)) as c:
        assert (await c.post("/chat")).status_code == 200
        assert (await c.post("/chat")).status_code == 429


async def test_chat_and_default_buckets_are_separate():
    async with _client(_make_app(FakeClock(), chat=1, default=3)) as c:
        h = _bearer("t1")
        await c.post("/chat", headers=h)
        assert (await c.post("/chat", headers=h)).status_code == 429
        for _ in range(3):
            assert (await c.get("/children", headers=h)).status_code == 200
        assert (await c.get("/children", headers=h)).status_code == 429


async def test_health_and_docs_never_limited_and_options_not_counted():
    async with _client(_make_app(FakeClock(), chat=1, default=1)) as c:
        for _ in range(30):
            assert (await c.get("/health")).status_code == 200
            assert (await c.get("/openapi.json")).status_code == 200
        preflight = {"Origin": "http://localhost:3000", "Access-Control-Request-Method": "POST"}
        for _ in range(10):
            assert (await c.options("/chat", headers=preflight)).status_code == 200
        assert (await c.post("/chat")).status_code == 200  # preflight không ăn hạn mức


async def test_429_still_carries_cors_headers():
    async with _client(_make_app(FakeClock(), chat=1)) as c:
        h = {**_bearer("t1"), "Origin": "http://localhost:3000"}
        await c.post("/chat", headers=h)
        r = await c.post("/chat", headers=h)
        assert r.status_code == 429
        assert r.headers["access-control-allow-origin"] == "http://localhost:3000"


def test_rate_limit_settings_defaults(monkeypatch):
    """Mặc định bật, 20/phút cho chat, 120/phút cho route còn lại (test suite tắt qua env nên đặt lại ở đây)."""
    from src.config import Settings

    monkeypatch.delenv("PEDISAFE_RATE_LIMIT_ENABLED", raising=False)
    s = Settings(_env_file=None)
    assert s.pedisafe_rate_limit_enabled is True
    assert (s.pedisafe_rate_limit_chat_per_min, s.pedisafe_rate_limit_default_per_min) == (20, 120)
