# Deploy — Railway (backend) + Vercel (frontend)

`push` lên `main` → `.github/workflows/deploy.yml` chạy trên self-hosted runner: CI (ruff + pytest) → Railway (`railway up`) và Vercel (`vercel build/deploy --prebuilt`) song song.

## 1. Railway (một lần)

Project `p050` / service `p050` đã tạo sẵn (chưa có deployment). Build bằng `Dockerfile` + `railway.json` (health check `/health`).

```bash
railway link            # chọn project p050, environment production
railway variable set --service p050 --skip-deploys \
  APP_ENV=production \
  PEDISAFE_DOCTOR_TOKEN=<mã bác sĩ ngẫu nhiên> \
  PEDISAFE_PARENT_TOKENS=<token phụ huynh>:demo \
  CORS_ORIGINS=https://<tên-project>.vercel.app
railway domain --service p050     # tạo URL công khai → dùng cho NEXT_PUBLIC_API_URL
```

**SQLite cần volume**, nếu không mỗi lần redeploy mất ca bác sĩ / số đo đã nhập (3 bé demo vẫn tự seed lại):

```bash
railway volume add --mount-path /data   # chọn service p050 nếu được hỏi
railway variable set --service p050 --skip-deploys PEDISAFE_DB_PATH=/data/pedisafe.db RAILWAY_RUN_UID=0
```

(`RAILWAY_RUN_UID=0` để container ghi được vào volume; không mount volume lên `/app/data` vì sẽ che các file tri thức y khoa.)

Chạy 1 replica: rate limit đếm trong RAM theo process.

## 2. Vercel (một lần)

1. Tạo project từ repo, **Root Directory để trống** (workflow chạy `vercel` từ `frontend/`; đặt `frontend` ở đây sẽ bị lồng đôi).
2. Environment Variables (Production):
   - `NEXT_PUBLIC_API_URL` = URL Railway (không có `/` cuối)
   - `NEXT_PUBLIC_PARENT_TOKEN` = đúng một token trong `PEDISAFE_PARENT_TOKENS`
3. `cd frontend && npx vercel link` → lấy `orgId` và `projectId` trong `frontend/.vercel/project.json`.

`NEXT_PUBLIC_*` được nhúng lúc build: đổi giá trị thì phải deploy lại frontend. Token phụ huynh nằm trong bundle JS nên ai cũng đọc được — đây là xác thực demo, không phải đăng nhập thật.

## 3. GitHub secrets (Settings → Secrets and variables → Actions)

| Secret | Lấy ở đâu |
|---|---|
| `RAILWAY_TOKEN` | Railway → p050 → Settings → Tokens (project token, env production) |
| `VERCEL_TOKEN` | vercel.com/account/tokens |
| `VERCEL_ORG_ID`, `VERCEL_PROJECT_ID` | `frontend/.vercel/project.json` |

Runner phải đăng ký đúng repo chạy workflow (hiện đăng ký cho `AI20K-Build-Phase-Cohort-5/P-050`, label `team-50`) và container cần ra được internet (npx tải CLI).

## 4. Kiểm tra

```bash
curl https://<railway-domain>/health          # {"status":"ok","env":"production"}
```

Mở URL Vercel → trang phụ huynh load được bé demo; `/doctor` vào bằng `PEDISAFE_DOCTOR_TOKEN`.
