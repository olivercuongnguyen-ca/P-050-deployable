# Deploy production (CLI, không cần quyền GitHub)

| Phần | Nền tảng |
|---|---|
| Frontend `frontend/` (Next.js) | Vercel |
| Backend FastAPI (`Dockerfile`, `railway.toml`) | Railway, **1 replica** |
| SQLite | Railway Volume mount tại `/data` |

## 1. Backend — Railway
```bash
npm i -g @railway/cli
railway login
railway init            # tạo project mới
railway up              # upload thư mục hiện tại, build Dockerfile
```
Trong Railway dashboard:
1. Service → Volumes → Add Volume, mount path `/data` (KHÔNG dùng `/app/data`, sẽ che bảng WHO trong image).
2. Variables:
   - `PEDISAFE_DB_PATH=/data/pedisafe.db`
   - `CORS_ORIGINS=https://<app>.vercel.app` (cập nhật sau khi có domain Vercel)
   - `CORS_ORIGIN_REGEX=https://<app>-.*\.vercel\.app` (tùy chọn, cho preview deploy)
   - `ANTHROPIC_API_KEY` hoặc `OPENAI_API_KEY`, `PEDISAFE_LLM_PROVIDER=auto` (bỏ trống key = mock)
3. Settings → Networking → Generate Domain. Kiểm tra `https://<domain>/health`.

## 2. Frontend — Vercel
```bash
npm i -g vercel
cd frontend
vercel login
vercel link
vercel env add NEXT_PUBLIC_API_URL production   # dán URL Railway, không có dấu / cuối
vercel --prod
```
`NEXT_PUBLIC_*` được nhúng lúc build: đổi giá trị thì phải `vercel --prod` lại.

## 3. Nối hai bên
Lấy domain Vercel → đặt vào `CORS_ORIGINS` trên Railway → service tự redeploy.

## Lưu ý
- DB production bắt đầu rỗng, tự seed 3 bé demo ở lần chạy đầu. Chưa có đăng nhập: ai có URL cũng thêm được bé.
- `care_cards.yaml` / lịch tiêm còn `verified: false` — kiểm chứng y khoa trước khi mở công khai.
- Backup định kỳ `/data/pedisafe.db`.
- Các CLI upload cả thư mục: đảm bảo không có secret ngoài `.env` (đã nằm trong `.dockerignore`/`.gitignore`).
