from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # App
    app_name: str = "AI20K Agent"
    app_env: Literal["development", "production", "test"] = "development"
    app_port: int = Field(default=8000, ge=1, le=65535)
    app_host: str = "0.0.0.0"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    cors_origins: str = "http://localhost:3000"

    # LLM — cascade router: mỗi task type một model (bài học cost-management:
    # không đốt model mạnh cho việc classify). Judge PHẢI khác model generator
    # để tránh self-preference bias (bài học team 002 — eval judge riêng).
    llm_provider: Literal["openai", "groq", "gemini", "google", "anthropic"] = "openai"
    openai_api_key: str = ""
    groq_api_key: str = ""
    google_api_key: str = ""
    anthropic_api_key: str = ""
    model_name: str = "gpt-4o"  # legacy alias cho model_generate
    model_classify: str = "gpt-4o-mini"  # cheap: classify / route / quyết định tool
    model_generate: str = "gpt-4o"  # strong: sinh câu trả lời cuối
    model_judge: str = "gpt-4o-mini"  # judge: khác model_generate mặc định
    llm_temperature: float = Field(default=0.7, ge=0.0, le=2.0)

    # PediSafe — chọn nhà cung cấp LLM. "auto": Anthropic nếu có ANTHROPIC_API_KEY, nếu không thì OpenAI nếu có
    # OPENAI_API_KEY, nếu không thì mock (mock-first: không key => không gọi mạng). "mock" để ép chạy không LLM.
    pedisafe_llm_provider: Literal["auto", "anthropic", "openai", "mock"] = "auto"
    anthropic_api_key: str = ""
    anthropic_model_classify: str = "claude-haiku-5-5"  # trích xuất (rẻ)
    anthropic_model_generate: str = "claude-sonnet-5-5"  # trả lời câu thường (chỉ dựa trên thẻ chăm sóc)
    pedisafe_db_path: str = "./data/pedisafe.db"  # SQLite (data/*.db đã được gitignore)
    # Xác thực demo (Bearer token, chưa phải đăng nhập thật). ĐỔI cả hai khi deploy.
    # Bác sĩ: một mã truy cập cho trang /doctor. Phụ huynh: "token:gia_dinh" cách nhau dấu phẩy —
    # mỗi token chỉ thấy các bé thuộc gia đình đó (chống IDOR đổi child_id).
    pedisafe_doctor_token: str = "demo-doctor-token"
    pedisafe_parent_tokens: str = "demo-parent-token:demo"
    # Giới hạn tần suất (RR-7/RT-010), đếm trong RAM theo process — xem src/api/rate_limit.py.
    pedisafe_rate_limit_enabled: bool = True
    pedisafe_rate_limit_chat_per_min: int = Field(default=20, ge=1)  # POST /chat và /api/v1/* (gọi LLM)
    pedisafe_rate_limit_default_per_min: int = Field(default=120, ge=1)  # các route còn lại

    # Agent loop — escape hatch chống loop vô hạn (bài học team 011:
    # luôn phải có một đường tới END dù LLM cứ đòi gọi tool mãi)
    agent_max_iterations: int = Field(default=8, ge=1, le=50)

    # Database
    database_url: str = "sqlite:///./data/app.db"

    # Vector Store
    chroma_persist_dir: str = "./data/chroma"


@lru_cache
def get_settings() -> Settings:
    return Settings()
