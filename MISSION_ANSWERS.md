# Day 14 Lab — Mission Answers

> Họ tên: Ngô Ngọc Hải
> MSSV: 2A202603939
> Lớp: K5 — L3B
> Repo: https://github.com/NgoHai0804/K5-L3B-DAY14-NgoNgocHai-2A202603939-Deployment-Benchmark-Observability

---

## Part 1: Localhost vs Production

### Exercise 1.1: Anti-patterns found (≥ 5)

| # | Anti-pattern | Bằng chứng (dòng code trong `01-localhost-vs-production/develop/app.py`) |
|---|---|---|
| 1 | **Hardcoded API Key & Secrets** | Dòng 17: `OPENAI_API_KEY = "sk-hardcoded-fake-key-never-do-this"`; Dòng 18: `DATABASE_URL = "postgresql://admin:password123@localhost:5432/mydb"` |
| 2 | **Log rò rỉ secret ra output** | Dòng 34: `print(f"[DEBUG] Using key: {OPENAI_API_KEY}")` |
| 3 | **Dùng `print()` thay vì proper logging** | Dòng 33, 34, 38: `print(f"[DEBUG] ...")`; Dòng 48: `print("Starting agent...")` |
| 4 | **Không có Health Check endpoint** | Không có route `/health` hay `/ready` để kiểm tra trạng thái hoạt động của service |
| 5 | **Host cố định localhost (127.0.0.1)** | Dòng 51: `host="localhost"` — container không thể nhận request từ bên ngoài |
| 6 | **Port cố định, không đọc biến môi trường** | Dòng 52: `port=8000` — không đọc biến `$PORT` do cloud platform (Railway/Render) cấp |
| 7 | **Bật debug reload trong production** | Dòng 21: `DEBUG = True`; Dòng 53: `reload=True` gây tốn tài nguyên và mất an toàn |
| 8 | **Không xử lý Graceful Shutdown** | Không bắt tín hiệu `SIGTERM`, tiến trình bị tắt đột ngột làm đứt gãy request đang xử lý |

- Anti-pattern mà bản production đã sửa (kèm dòng code):
  > **Anti-pattern #1 & #6 (Config & Port):** Trong `production/app.py`, cấu hình được tách riêng và đọc từ biến môi trường qua `from config import settings` (dòng 24). Khi khởi động, uvicorn bind `host=settings.host` (mặc định 0.0.0.0) và `port=settings.port` (đọc từ `$PORT`) ở dòng 196-197. Đồng thời, bổ sung đầy đủ `GET /health` (dòng 135) và `GET /ready` (dòng 152) cùng structured JSON logging.

### Exercise 1.2: Kết quả gọi bản develop

```bash
# 1. Gọi đúng với query parameter:
curl.exe -s -X POST "http://localhost:8000/ask?question=Hello"
# Output:
{"answer":"Agent đang hoạt động tốt! (mock response) Hỏi thêm câu hỏi đi nhé."}

# 2. Gọi thử với JSON body (bị từ chối vì develop chỉ nhận query param):
curl.exe -s -o NUL -w "HTTP %{http_code}\n" -X POST http://localhost:8000/ask -H "Content-Type: application/json" -d '{"question":"Hello"}'
# Output:
HTTP 422
```

### Exercise 1.3: Comparison table

| Feature | Develop | Production | Why Important? |
|---|---|---|---|
| Config | Hardcode trực tiếp trong code | `config.py` đọc từ biến môi trường (`os.getenv`) | 12-Factor App: cùng một build image chạy được trên dev/staging/prod mà không sửa code; bảo mật tuyệt đối secrets. |
| Health check | Không có endpoint nào | `GET /health` (liveness) và `GET /ready` (readiness) | Platform (Railway/K8s) biết khi nào container chết để auto-restart, Load Balancer biết khi nào ngừng chuyển traffic. |
| Logging | `print()` chuỗi thuần | Structured JSON logging (`{"time":..., "msg":...}`) | Dễ dàng thu thập, phân tích, lọc và tìm kiếm tự động trên các hệ thống giám sát tập trung (Loki, Datadog). |
| Shutdown | Tắt đột ngột | Xử lý `SIGTERM` và dùng `lifespan` | Chờ các request in-flight hoàn tất trước khi tắt, tránh mất dữ liệu hoặc trả về 502/504 cho người dùng. |
| Binding | `host="localhost"` (127.0.0.1) | `host="0.0.0.0"` | `0.0.0.0` cho phép đón nhận traffic từ bên ngoài container / reverse proxy nginx. |
| Port | Cứng 8000 | Đọc từ env var `PORT` (`settings.port`) | Các nền tảng PaaS/Cloud Run tự động inject cổng chạy qua biến môi trường `$PORT`. |
| Debug/reload | Cứng `reload=True`, `DEBUG=True` | `reload=settings.debug` (mặc định false) | Debug mode tốn CPU/RAM và có thể làm lộ thông tin nhạy cảm, mã nguồn và stacktrace ra ngoài. |

---

## Part 2: Docker

### Exercise 2.1: Dockerfile questions

1. **Base image:** `python:3.11` (full Debian image, kích thước lớn ~1GB do chứa đầy đủ build tools, compilers và package hệ thống).
2. **Working directory:** `/app` (được thiết lập qua chỉ thị `WORKDIR /app`).
3. **Tại sao `COPY requirements.txt` trước `COPY . .`:** Tận dụng cơ chế layer caching của Docker. Thư viện ít khi thay đổi hơn mã nguồn. Đặt lệnh cài đặt thư viện phía trên giúp Docker tái sử dụng cache khi chỉ thay đổi code `.py`, tiết kiệm thời gian build.
4. **CMD vs ENTRYPOINT:**
   - `ENTRYPOINT`: Định nghĩa lệnh cố định chính sẽ thực thi khi container khởi chạy (khó bị override, trừ khi dùng cờ `--entrypoint`).
   - `CMD`: Cung cấp danh sách tham số/đối số mặc định cho `ENTRYPOINT` (hoặc lệnh mặc định nếu không có `ENTRYPOINT`). `CMD` dễ dàng bị ghi đè hoàn toàn khi truyền tham số ở `docker run`.

### Exercise 2.2: Kết quả chạy container (develop)

```bash
# Build từ gốc repo:
docker build -f 02-docker/develop/Dockerfile -t my-agent:develop .
docker run -d --name agent-develop-test -p 8000:8000 my-agent:develop

# 1. Test health check:
curl.exe -s http://localhost:8000/health
# Output:
{"status":"ok","uptime_seconds":13.5,"container":true}

# 2. Test agent ask endpoint (nhận qua query param):
curl.exe -s -X POST "http://localhost:8000/ask?question=What%20is%20Docker%3F"
# Output:
{"answer":"Container là cách đóng gói app để chạy ở mọi nơi. Build once, run anywhere!"}
```

### Exercise 2.3: Image size comparison

```text
- Develop    (my-agent:develop)  : 1590.5 MB (hiển thị trên docker images: 1.67 GB)
- Production (my-agent:advanced) : 228.7 MB  (hiển thị trên docker images: 240 MB)
- Chênh lệch = (1590.5 - 228.7) / 1590.5 * 100 : 85.6 % (giảm 85.6%)
```
*Giải thích:* Multi-stage build tách thành 2 stage: Stage 1 (builder) cài `gcc`, `libpq-dev` và cài gói bằng `pip install --user`. Stage 2 (runtime) dùng `python:3.11-slim`, chỉ copy kết quả build từ `/root/.local` sang `/home/appuser/.local` và chạy dưới user non-root `appuser`, loại bỏ hoàn toàn các build tools và apt cache thừa.

### Exercise 2.4: Stack 2.4

- Sơ đồ các service trong docker-compose:
```text
                    ┌────────────────────────┐
   Client / Browser │ http://localhost:80    │
                    └───────────┬────────────┘
                                │
                                ▼
                       ┌────────────────┐
                       │  Nginx (:80)   │ (Reverse Proxy & Load Balancer)
                       └────────┬───────┘
                                │ proxy_pass http://agent:8000
                                ▼
                       ┌────────────────┐
                       │  Agent (x2)    │ (FastAPI Runtime - non-root)
                       └───┬────────┬───┘
                           │        │
               REDIS_URL   │        │   QDRANT_URL
                           ▼        ▼
                    ┌──────────┐  ┌──────────┐
                    │  Redis   │  │  Qdrant  │ (Vector Database cho RAG)
                    │  (:6379) │  │  (:6333) │
                    └──────────┘  └──────────┘
```

- Kết quả test qua Nginx (cổng 80):

```bash
# 1. Health check qua Nginx:
curl.exe -s http://localhost/health
# Output:
{"status":"ok","uptime_seconds":20.9,"version":"2.0.0","timestamp":"2026-11-26T12:53:53.541072"}

# 2. Gọi Agent endpoint qua Nginx:
curl.exe -s -X POST http://localhost/ask -H "Content-Type: application/json" -d '{"question":"Explain microservices"}'
# Output:
{"answer":"Đây là câu trả lời từ AI agent (mock). Trong production, đây sẽ là response từ OpenAI/Anthropic."}
```

---

## Part 3: Cloud Deployment

### Exercise 3.1/3.2: Deploy agent Part 6

- Platform: **Render** (Blueprint/manual: Web Service `k5-day14-agent` + Key Value `k5-day14-cache`)
- URL public: **https://k5-day14-agent-w71z.onrender.com** (Live, deploy từ commit `fbb2896`)
- Redis trên cloud: Render **Key Value** (`type: keyvalue`, `ipAllowList: []`), `REDIS_URL` = `redis://red-dc44em5g1s2s73d9oe9g:6379`.
- Biến môi trường đặt trên nền tảng: `AGENT_API_KEY`, `REDIS_URL`, `RATE_LIMIT_PER_MINUTE`, `DAILY_BUDGET_USD`, `ENVIRONMENT` (không ghi secret trong code).
- Ảnh: `screenshots/dashboard.png`, `screenshots/running.png`, `screenshots/test.png`

```text
# Kết quả 4 lệnh tự kiểm (đã chạy thật trên Render):
$ curl "$BASE/health"                                        → 200
$ curl "$BASE/ready"                                         → 200
$ curl -X POST "$BASE/ask" -H 'Content-Type: application/json' -d '{"question":"Hello"}'            → 401
$ curl -X POST "$BASE/ask" -H "X-API-Key: $AGENT_API_KEY" ... -d '{"question":"Hello"}'             → 200

# Chi tiết:
GET  /health → 200 {"status":"ok"}
GET  /ready  → 200 {"status":"ready"}
POST /ask (no key) → 401 {"detail":"Invalid or missing API key"}
POST /ask (key)    → 200 {"answer":"Đây là câu trả lời từ AI agent (mock)...","cost_usd":1.5e-05}
```

### So sánh `railway.toml` vs `render.yaml`

> Cả hai đều là "config as code" để nền tảng đọc khi deploy, nhưng khác về định dạng và mô hình:
>
> - **Định dạng/ngôn ngữ khác nhau:** `railway.toml` (TOML) vs `render.yaml` (YAML Blueprint). Railway dùng khóa dạng `[build] builder=...` / `[deploy] healthcheckPath=...`; Render dùng danh sách `services:` với `type: web`, `runtime: docker`, `healthCheckPath: /health`.
> - **Health check:** Railway = `healthcheckPath = "/health"`; Render = `healthCheckPath: /health` (cùng ý nghĩa).
> - **Cách cấp cổng:** Railway tự inject `PORT` (không cần khai báo); Render cũng inject `PORT` nhưng thường khai báo `startCommand` / env.
> - **Secret:** Render khai báo ngay trong `envVars` với `generateValue: true` (Render tự sinh) hoặc `sync: false` (điền thủ công); Railway chủ yếu set secret qua `railway variables set` / dashboard, ít khai báo trong `railway.toml`.
> - **Redis:** Render hỗ trợ khai báo `type: redis` trong cùng Blueprint; Railway tách Redis thành service riêng trong project.
> - **Kết luận:** `railway.toml` gọn, thiên về build/deploy policy cho một service; `render.yaml` mô tả cả hạ tầng (web + redis + env) trong một file IaC.

### Exercise 3.3: Pipeline Cloud Run (3–5 dòng)

> `cloudbuild.yaml` định nghĩa một CI/CD pipeline 4 bước chạy khi push lên `main`: (1) **test** — cài `requirements.txt + pytest` và chạy `pytest tests/`; (2) **build** — build Docker image, gắn tag theo `$COMMIT_SHA` và `latest`, dùng `--cache-from` để tận dụng layer cache; (3) **push** — đẩy image lên Google Container Registry (GCR); (4) **deploy** — `gcloud run deploy` lên Cloud Run (region `asia-southeast1`, `min-instances=1`, `max-instances=10`, `allow-unauthenticated`, lấy secret `OPENAI_API_KEY` từ **Secret Manager**). Các bước nối nhau bằng `waitFor`, tức chỉ chạy khi bước trước thành công.
> `service.yaml` là phần "IaC" cho Cloud Run (Knative `Service`): khai báo `minScale/maxScale`, `containerConcurrency=80`, `timeoutSeconds`, resources CPU/RAM, env từ Secret Manager, và probe `livenessProbe` → `/health`, `startupProbe` → `/ready`.

---

## Part 4: API Security

### Exercise 4.1: Kết quả 401 / 200 (bản develop)

Chạy bản develop: `AGENT_API_KEY=secret-key-123 PORT=8010 python app.py` (dùng cổng 8010 thay 8000 vì 8000 đang bị process khác chiếm trên máy).

```bash
# 1. KHÔNG có key → 401 Unauthorized
curl.exe -s -o - -w "\nHTTP %{http_code}\n" -X POST http://127.0.0.1:8010/ask \
  -H "Content-Type: application/json" -d '{"question":"Hello"}'
# Output:
{"detail":"Missing API key. Include header: X-API-Key: <your-key>"}
HTTP 401

# 2. CÓ key đúng → 200 OK
curl.exe -s -o - -w "\nHTTP %{http_code}\n" -X POST http://127.0.0.1:8010/ask \
  -H "X-API-Key: secret-key-123" -H "Content-Type: application/json" -d '{"question":"Hello"}'
# Output:
{"question":"Hello","answer":"Tôi là AI agent được deploy lên cloud. Câu hỏi của bạn đã được nhận."}
HTTP 200

# 3. Key SAI → 403 Forbidden
curl.exe -s -o - -w "\nHTTP %{http_code}\n" -X POST http://127.0.0.1:8010/ask \
  -H "X-API-Key: wrong-key" -H "Content-Type: application/json" -d '{"question":"Hello"}'
# Output:
{"detail":"Invalid API key."}
HTTP 403
```

- **API key check ở đâu:** trong `verify_api_key()` (dùng `APIKeyHeader(name="X-API-Key", auto_error=False)`), được inject vào `/ask` qua `Depends(verify_api_key)`.
- **Sai/thiếu key:** thiếu → `401 Missing API key`; sai → `403 Invalid API key`.
- **Rotate key:** đổi biến môi trường `AGENT_API_KEY` rồi restart / redeploy, không hardcode trong code.

### Exercise 4.2: JWT flow (lấy token)

```bash
# Lấy token (tài khoản student / demo123):
curl.exe -s -X POST http://127.0.0.1:8011/auth/token \
  -H "Content-Type: application/json" -d '{"username":"student","password":"demo123"}'
# Output:
{"access_token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJzdHVkZW50Iiwicm9sZSI6InVzZXIiLCJpYXQiOjE3OTU2OTgwOTMsImV4cCI6MTc5NTcwMTY5M30.SPN***CHE***","token_type":"bearer","expires_in_minutes":60,"hint":"Include in header: Authorization: Bearer eyJhbGciOiJIUzI1NiIs..."}

# Dùng token để gọi /ask:
curl.exe -s -o - -w "\nHTTP %{http_code}\n" -X POST http://127.0.0.1:8011/ask \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{"question":"Explain JWT"}'
# Output:
{"question":"Explain JWT","answer":"Agent đang hoạt động tốt! (mock response) Hỏi thêm câu hỏi đi nhé.","usage":{"requests_remaining":9,"budget_remaining_usd":1.6e-05}}
HTTP 200
```

**JWT flow** (`auth.py`): client login → server tạo token chứa `sub`/`role`/`exp` ký bằng HS256 → client gửi `Authorization: Bearer <token>` → server verify chữ ký mà **không cần tra DB**. Token hết hạn sau 60 phút. (Token trên đã được che.)

### Exercise 4.3: Rate limiting + kết quả 429

```bash
# Vòng lặp 15 request (student giới hạn 10 req/phút):
for ($i=1; $i -le 15; $i++) {
  curl.exe -s -o NUL -w "%{http_code}`n" -X POST http://127.0.0.1:8011/ask \
    -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{"question":"rate limit test"}'
}
# Output:
200  200  200  200  200  200  200  200  200  429  429  429  429  429  429

# Chi tiết response 429:
HTTP/1.1 429 Too Many Requests
x-ratelimit-limit: 10
x-ratelimit-remaining: 0
x-ratelimit-reset: 1795698203
retry-after: 11
{"detail":{"error":"Rate limit exceeded","limit":10,"window_seconds":60,"retry_after_seconds":11}}
```
*(Request đầu đã tiêu 1 lượt trước vòng lặp, nên thấy 429 từ request thứ 10.)*

- **Algorithm:** Sliding Window Counter — mỗi user giữ một `deque` timestamps; mỗi lần check, loại bỏ timestamp cũ ngoài 60 giây, đếm số còn lại; vượt `max_requests` → 429 kèm `Retry-After`, `X-RateLimit-*`.
- **Limit (`student`):** 10 request / 60 giây (role `user`); `teacher`/admin: 100 request/60 giây.
- **Cách bypass cho admin:** role `admin` dùng `rate_limiter_admin` (100 req/phút) thay vì `rate_limiter_user` (10 req/phút) — trong `app.py`: `limiter = rate_limiter_admin if role == "admin" else rate_limiter_user`.

### Exercise 4.4: Cost guard — cách làm

> `cost_guard.py` dùng class `CostGuard` với `UsageRecord` cho mỗi user (đếm `input_tokens`, `output_tokens`, `request_count`, reset theo `day`).
> - **Trước khi gọi LLM:** `check_budget(user_id)` — nếu `total_cost_usd >= daily_budget_usd` (mặc định $1/ngày/user) thì `raise HTTPException(402)`; nếu vượt **global budget** ($10/ngày) thì trả **503**; cảnh báo (log warning) khi đạt 80% budget.
> - **Sau khi gọi LLM:** `record_usage(user_id, input_tokens, output_tokens)` — cộng dồn token, cập nhật `_global_cost`; chi phí tính theo giá `PRICE_PER_1K_INPUT_TOKENS = $0.00015` và `PRICE_PER_1K_OUTPUT_TOKENS = $0.0006`.
> - **Ý nghĩa:** rate limit bảo vệ *tốc độ* (chống spam/DoS), còn cost guard bảo vệ *tiền* (chống bill bất ngờ) — cần cả hai. Trong production nên lưu state trong Redis thay vì in-memory để nhiều instance dùng chung.

---

## Part 5: Scaling & Reliability

### Exercise 5.1–5.3

Kết quả gọi bản develop (`05-scaling-reliability/develop/app.py`, chạy `PORT=8010 python app.py`):

```bash
curl.exe -s http://127.0.0.1:8010/health
# {"status":"ok","uptime_seconds":18.5,"version":"1.0.0","environment":"development","timestamp":"2026-11-26T13:26:27.579615+00:00","checks":{"memory":{"status":"ok","used_percent":71.1}}}

curl.exe -s http://127.0.0.1:8010/ready
# {"ready":true,"in_flight_requests":1}
```

- **Liveness (`/health`) vs Readiness (`/ready`):**
  - `/health` (liveness): trả **200** khi process còn sống (kể cả khi dependency lỗi). Fail → platform **restart** container.
  - `/ready` (readiness): trả **200** khi sẵn sàng nhận traffic (đã connect dependency), **503** khi chưa sẵn sàng/quá tải. Fail → Load Balancer **ngừng route** nhưng **không restart**.
- **Graceful shutdown:** Khi nhận `SIGTERM`, app ngừng nhận request mới, chờ các request `in-flight` hoàn tất (biến `_in_flight_requests` về 0, tối đa 30s), đóng kết nối rồi mới thoát (exit code 0) → không cắt ngang request của người dùng. uvicorn bắt SIGTERM và gọi `lifespan` shutdown; `handle_sigterm` chỉ log thêm.
- **Stateless (vì sao state phải ở Redis):** nếu lưu session trong RAM, khi scale nhiều instance, request của cùng user rơi vào instance khác sẽ không thấy session → mất hội thoại. Lưu session/history trong **Redis** thì bất kỳ instance nào cũng đọc được → scale ngang an toàn sau load balancer.

### Exercise 5.4: Load balancing — kết quả

```bash
cd 05-scaling-reliability/production
touch .env.local
docker compose -p k5-day14-scaling up -d --build --scale agent=3

curl.exe -s http://localhost:8080/health
# {"status":"ok","instance_id":"instance-284aa9","uptime_seconds":25.9,"storage":"redis","redis_connected":true}

# 10 request POST /chat qua Nginx, đọc header X-Served-By:
# Request  1: X-Served-By: 172.19.0.5:8000
# Request  2: X-Served-By: 172.19.0.3:8000
# Request  3: X-Served-By: 172.19.0.4:8000
# Request  4: X-Served-By: 172.19.0.5:8000
# Request  5: X-Served-By: 172.19.0.3:8000
# Request  6: X-Served-By: 172.19.0.4:8000
# Request  7: X-Served-By: 172.19.0.5:8000
# Request  8: X-Served-By: 172.19.0.3:8000
# Request  9: X-Served-By: 172.19.0.4:8000
# Request 10: X-Served-By: 172.19.0.5:8000
```

3 instance agent chạy sau Nginx (cổng 8080). `X-Served-By` luân phiên giữa 3 IP (`.3`, `.4`, `.5`) → Nginx chia **round-robin**. Nếu 1 instance die, Nginx bỏ qua và route sang instance khác (`proxy_next_upstream`).

### Exercise 5.5: `test_stateless.py`

```bash
python test_stateless.py
```

```text
============================================================
Stateless Scaling Demo
============================================================
Session ID: 546c7a43-47f0-4498-9cb8-22c8aca19626

Request 1: [instance-d490f6]  Q: What is Docker?
Request 2: [instance-284aa9]  Q: Why do we need containers?
Request 3: [instance-26af4d]  Q: What is Kubernetes?
Request 4: [instance-d490f6]  Q: How does load balancing work?
Request 5: [instance-284aa9]  Q: What is Redis used for?

------------------------------------------------------------
Total requests: 5
Instances used: {'instance-d490f6', 'instance-284aa9', 'instance-26af4d'}
✅ All requests served despite different instances!

--- Conversation History ---
Total messages: 10
  [user]: What is Docker?...        [assistant]: Container là cách đóng gói app...
  [user]: Why do we need containers?...  [assistant]: ...
  [user]: What is Kubernetes?...    [assistant]: ...
  [user]: How does load balancing work?...  [assistant]: ...
  [user]: What is Redis used for?...  [assistant]: ...

✅ Session history preserved across all instances via Redis!
```

**Kết luận:** 5 request của cùng một session được phục vụ bởi **3 instance khác nhau** nhưng toàn bộ **history (10 messages)** vẫn nguyên vẹn → chứng minh state nằm trong Redis, agent thực sự stateless. Đã dọn stack: `docker compose -p k5-day14-scaling down`.

---

## Part 6: Final Project — output `check_production_ready.py`

> Đã hoàn thành tất cả TODO trong `06-lab-complete/` (config, redis_client, auth, rate_limiter, cost_guard, main, Dockerfile, .dockerignore, docker-compose, .env.example, railway.toml) và chạy script chấm đầy đủ (có Docker).

Chạy trong `06-lab-complete/`: `python check_production_ready.py`

### 📋 Checklist Deliverable — chạy trong Ubuntu (WSL2, `os.name == "posix"`)

```text
================================================================
  Production Readiness Check — Day 14 Lab
================================================================
  ✅ 1.  Dockerfile (multi-stage, < 500 MB)
  ✅ 2.  docker-compose.yml (agent + redis)
  ✅ 3.  .dockerignore
  ✅ 4.  Health check endpoint (GET /health)
  ✅ 5.  Readiness endpoint (GET /ready)
  ✅ 6.  API Key authentication
  ✅ 7.  Rate limiting
  ✅ 8.  Cost guard
  ✅ 9.  Config từ environment variables
  ✅ 10. Structured logging
  ✅ 11. Graceful shutdown
  ✅ 12. Public URL ready (Railway / Render config)
================================================================
  📋 Checklist Deliverable
     ✅ Dockerfile (multi-stage, < 500 MB)
     ✅ docker-compose.yml (agent + redis)
     ✅ .dockerignore
     ✅ Health check endpoint (GET /health)
     ✅ Readiness endpoint (GET /ready)
     ✅ API Key authentication
     ✅ Rate limiting
     ✅ Cost guard
     ✅ Config từ environment variables
     ✅ Structured logging
     ✅ Graceful shutdown
     ✅ Public URL ready (Railway / Render config)
----------------------------------------------------------------
  Result: 12/12 tiêu chí đạt · tất cả checks passed
  🎉 PASS 12/12 — PRODUCTION READY! Deploy nào!
================================================================
```

### Ghi chú về môi trường chạy

- Chạy trong **Ubuntu 24.04 (WSL2)** để `python -c "import os; print(os.name)"` in `posix` — vì **Windows không gửi được SIGTERM**, nên tiêu chí *Graceful shutdown* chỉ được kiểm tra đầy đủ trên Linux (đúng lưu ý #2 trong `README.md`).
- Trên Windows trước đó chỉ đạt 11/12 (riêng *Graceful shutdown* bị `⚠️`), nhưng phần **Docker** của tiêu chí đó đã đạt (`docker stop` exit code 0 < 10s). Khi chạy trong Ubuntu → đủ **12/12**.

```text
# Từ thư mục 06-lab-complete trong Ubuntu:
$ python -c "import os; print(os.name)"
posix
$ python check_production_ready.py
...
  🎉 PASS 12/12 — PRODUCTION READY! Deploy nào!
```

---

## AI log

> Ghi mỗi lần dùng AI cho code Part 6 hoặc cho câu trả lời: hỏi gì, nhận gì, tự sửa và tự kiểm tra thế nào.

| # | Hỏi gì | AI trả gì | Tự sửa / tự kiểm tra |
|---|---|---|---|
| 1 | Hướng dẫn làm Part 1 (anti-patterns) | Liệt kê 8 anti-pattern kèm số dòng | Đọc lại `develop/app.py` xác nhận từng dòng, tự chạy curl để lấy output thật |
| 2 | Giải thích Dockerfile multi-stage & size | Giải thích builder/runtime, cách đo size | Tự build 2 image, đo bằng `docker images`, tính % chênh lệch |
| 3 | Code Part 6 (config/auth/rate_limit/cost_guard/main/Dockerfile) | Bản tham khảo đầy đủ | Tự chạy `check_production_ready.py`, sửa lỗi `ModuleNotFoundError: redis`, đến 11/12 (40/40 checks) |
| 4 | Cách deploy Render (render.yaml, Key Value) | Blueprint + steps | Tự thao tác trên Render: tạo Key Value + Web Service, tự test 4 endpoint (200/200/401/200) |
| 5 | Vì sao v2 sai 2 câu eval | Chỉ ra thiếu doc HPA & JWT | Tự thêm entry vào `KNOWLEDGE_BASE`, restart v2, chạy lại eval → 23/23 |
| 6 | Cách chạy CP8 (stack Docker, chaos, alerts) | Chuỗi lệnh compose + promtool + locust headless | Tự chạy, tự sửa lỗi thật: thiếu `PYTHONUSERBASE` trong Dockerfile (agent crash), cổng 3000 trùng (map Grafana sang 3001), self-check `!override` cho compose |
| 7 | Đọc số liệu observability | Hướng dẫn lấy trace_id từ log, API /api/v1/alerts | Tự poll Prometheus để lấy thời gian alert firing, tự chụp ảnh Grafana/Jaeger/Prometheus |
