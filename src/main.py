from contextlib import asynccontextmanager
from datetime import date

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api.doctor_routes import router as doctor_router
from src.api.pedisafe_routes import router as pedisafe_router
from src.api.rate_limit import RateLimitMiddleware, SlidingWindowLimiter
from src.api.routes import router
from src.config import Settings, get_settings
from src.pedisafe import cases as pedisafe_cases
from src.pedisafe import db as pedisafe_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    print(f"Starting {settings.app_name} in {settings.app_env} mode")
    defaults = Settings.model_fields
    if settings.app_env == "production" and (
        settings.pedisafe_doctor_token == defaults["pedisafe_doctor_token"].default
        or settings.pedisafe_parent_tokens == defaults["pedisafe_parent_tokens"].default
    ):
        print("CẢNH BÁO: đang dùng token demo mặc định — đặt PEDISAFE_DOCTOR_TOKEN và PEDISAFE_PARENT_TOKENS khi deploy")
    conn = pedisafe_db.connect(settings.pedisafe_db_path)
    pedisafe_db.init_db(conn)
    if pedisafe_db.seed_demo(conn, date.today()):
        print("PediSafe: đã seed 3 bé demo")
    if pedisafe_cases.backfill_growth_cases(conn, date.today()):
        print("PediSafe: đã tạo ca cảnh báo tăng trưởng cho trang bác sĩ")
    conn.close()
    yield
    print("Shutting down...")


app = FastAPI(
    title="PediSafe AI",
    description="PediSafe MVP: theo dõi tăng trưởng, lịch tiêm, chatbot an toàn (cờ đỏ + chặn liều)",
    version="1.0.0",
    lifespan=lifespan,
)

settings = get_settings()
# Thứ tự quan trọng: middleware thêm SAU chạy NGOÀI cùng. Rate-limit thêm TRƯỚC CORS để CORS bọc ngoài
# → response 429 vẫn có header CORS (trình duyệt đọc được `detail` thay vì báo lỗi mạng).
if settings.pedisafe_rate_limit_enabled:
    app.state.rate_limiter = SlidingWindowLimiter()  # lộ ra để script đo (run_reliability_check) reset cửa sổ
    app.add_middleware(
        RateLimitMiddleware,
        chat_per_min=settings.pedisafe_rate_limit_chat_per_min,
        default_per_min=settings.pedisafe_rate_limit_default_per_min,
        limiter=app.state.rate_limiter,
    )
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api/v1")  # template ReAct agent
app.include_router(pedisafe_router)  # PediSafe API
app.include_router(doctor_router)  # trang bác sĩ (demo)


@app.get("/health")
async def health():
    return {"status": "ok", "env": settings.app_env}
