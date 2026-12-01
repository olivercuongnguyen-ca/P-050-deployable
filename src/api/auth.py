"""Xác thực demo cho API PediSafe: Bearer token cho bác sĩ và cho phụ huynh (theo gia đình).

Vì sao tồn tại: báo cáo Gate 03 (RT-005, RT-007, RT-002) cho thấy mọi endpoint đều mở — ai cũng
gửi được lời nhắn "của bác sĩ" và đọc được hồ sơ của bé khác bằng cách đổi child_id.

Đây CHƯA phải đăng nhập thật (không có tài khoản, mật khẩu, hết hạn phiên). Token lấy từ cấu hình
(`PEDISAFE_DOCTOR_TOKEN`, `PEDISAFE_PARENT_TOKENS`); so sánh bằng `hmac.compare_digest`.
  - Thiếu / sai token  -> 401.
  - Phụ huynh hỏi bé không thuộc gia đình mình -> 404 (không để lộ bé đó có tồn tại hay không).
"""
import hmac
import logging

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from src.config import get_settings

logger = logging.getLogger("pedisafe.auth")

_bearer = HTTPBearer(auto_error=False)


def _unauthorized(detail: str) -> HTTPException:
    return HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=detail,
                         headers={"WWW-Authenticate": "Bearer"})


def parent_token_map(raw: str) -> dict[str, str]:
    """'tok1:fam1,tok2:fam2' -> {tok1: fam1, tok2: fam2}. Bỏ qua mục rỗng / sai định dạng."""
    out: dict[str, str] = {}
    for item in raw.split(","):
        token, sep, family = item.strip().partition(":")
        if sep and token.strip() and family.strip():
            out[token.strip()] = family.strip()
    return out


def require_doctor(creds: HTTPAuthorizationCredentials | None = Depends(_bearer)) -> str:
    """Chỉ bác sĩ (có mã truy cập) mới xem/xử lý ca."""
    expected = get_settings().pedisafe_doctor_token
    if creds is None:
        raise _unauthorized("Cần đăng nhập bác sĩ (thiếu mã truy cập)")
    if not expected or not hmac.compare_digest(creds.credentials.encode(), expected.encode()):
        logger.warning("FAILED require_doctor: token không hợp lệ")
        raise _unauthorized("Mã truy cập bác sĩ không hợp lệ")
    return "doctor"


def require_parent(creds: HTTPAuthorizationCredentials | None = Depends(_bearer)) -> str:
    """Trả về gia đình của phụ huynh đang gọi API."""
    if creds is None:
        raise _unauthorized("Cần đăng nhập phụ huynh (thiếu token)")
    given = creds.credentials.encode()
    family = None
    for token, fam in parent_token_map(get_settings().pedisafe_parent_tokens).items():
        if hmac.compare_digest(given, token.encode()):
            family = fam
    if family is None:
        logger.warning("FAILED require_parent: token không hợp lệ")
        raise _unauthorized("Token phụ huynh không hợp lệ")
    return family
