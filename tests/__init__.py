"""Test suite PediSafe.

Tắt rate-limit cho toàn bộ test (đặt TRƯỚC khi `src.main` được import) để các test API cũ không dính 429.
Test của chính limiter nằm ở tests/test_api/test_rate_limit.py và tự dựng app riêng.
"""

import os

os.environ.setdefault("PEDISAFE_RATE_LIMIT_ENABLED", "false")
