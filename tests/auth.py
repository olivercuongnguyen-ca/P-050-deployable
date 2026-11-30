"""Token demo cho test API: /cases* dùng mã bác sĩ, còn lại dùng token phụ huynh (gia đình demo)."""
import httpx

from src.config import Settings

DOCTOR_TOKEN = Settings.model_fields["pedisafe_doctor_token"].default
PARENT_TOKEN = Settings.model_fields["pedisafe_parent_tokens"].default.split(":")[0]
DOCTOR = {"Authorization": f"Bearer {DOCTOR_TOKEN}"}
PARENT = {"Authorization": f"Bearer {PARENT_TOKEN}"}


class DemoAuth(httpx.Auth):
    """Tự gắn token theo đường dẫn, trừ khi request đã có sẵn header Authorization."""

    def auth_flow(self, request: httpx.Request):
        if "Authorization" not in request.headers:
            token = DOCTOR_TOKEN if request.url.path.startswith("/cases") else PARENT_TOKEN
            request.headers["Authorization"] = f"Bearer {token}"
        yield request
