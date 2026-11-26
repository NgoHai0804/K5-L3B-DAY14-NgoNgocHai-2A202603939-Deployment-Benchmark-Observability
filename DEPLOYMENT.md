# Deployment Information — Day 14

## Platform

**Render** (Blueprint / `render.yaml`) — Web Service (Docker) + Render Key Value (Redis).

## Public URL

```
https://k5-day14-agent-w71z.onrender.com
```

- Service: `k5-day14-agent` (Render Web Service, Docker) — **Live**
- Redis: `k5-day14-cache` (Render Key Value) — internal URL `redis://red-dc44em5g1s2s73d9oe9g:6379`
- Deploy từ commit `fbb2896` (branch `main`)

> Deploy: Render Dashboard → **New → Blueprint** → chọn repo này. Nếu Render không tự thấy file, đặt **Blueprint Path** = `06-lab-complete/render.yaml`.
> File `06-lab-complete/render.yaml` khai báo: 1 web service (runtime `docker`, `healthCheckPath: /health`) + 1 Key Value (`ipAllowList: []`), và tự wire `REDIS_URL` vào web service qua `fromService`.

## Environment Variables Set (trên Render)

| Biến | Nguồn |
|---|---|
| `AGENT_API_KEY` | `generateValue: true` (Render tự sinh — lấy giá trị ở tab Environment) |
| `REDIS_URL` | `fromService` → `k5-day14-cache` (`property: connectionString`) |
| `RATE_LIMIT_PER_MINUTE` | `10` |
| `DAILY_BUDGET_USD` | `1.0` |
| `ENVIRONMENT` | `production` |
| `PORT` | Render tự inject (app đọc `${PORT:-8000}` trong CMD) |

Không có secret nào ghi thẳng vào code hay repo.

## Test Commands

Thay `BASE` bằng URL Render và `KEY` bằng giá trị `AGENT_API_KEY` (tab Environment):

### 1. Health Check
```bash
curl -sS -o /dev/null -w '%{http_code}\n' "$BASE/health"     # → 200
```

### 2. Readiness (cần Redis đã kết nối)
```bash
curl -sS -o /dev/null -w '%{http_code}\n' "$BASE/ready"      # → 200
```

### 3. API Key authentication
```bash
# Không có key → 401
curl -sS -o /dev/null -w '%{http_code}\n' -X POST "$BASE/ask" \
  -H 'Content-Type: application/json' -d '{"question":"Hello"}'

# Có key đúng → 200
curl -sS -o /dev/null -w '%{http_code}\n' -X POST "$BASE/ask" \
  -H 'Content-Type: application/json' -H "X-API-Key: $KEY" -d '{"question":"Hello"}'
```

Kết quả thực tế (đã chạy, `2026-11-26`): `200  200  401  200`

```text
GET  /health → 200  {"status":"ok"}
GET  /ready  → 200  {"status":"ready"}
POST /ask (no key) → 401  {"detail":"Invalid or missing API key"}
POST /ask (key)    → 200  {"question":"Hello from Render","answer":"Đây là câu trả lời từ AI agent (mock)...","cost_usd":1.5e-05}
```

## Screenshots

- [Deployment dashboard](screenshots/dashboard.png)
- [Service running](screenshots/running.png)
- [Test results](screenshots/test.png)
