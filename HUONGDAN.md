# HUONGDAN.md — Hướng dẫn từng bước làm Lab Day 14

> **AICB-P1 · VinUniversity 2026 — Deployment, Benchmark & Observability**
> Tài liệu này đi kèm [CODE_LAB.md](CODE_LAB.md), [CHECKPOINTS.md](CHECKPOINTS.md), [README.md](README.md), [SUBMISSION.md](SUBMISSION.md) và [RUBRIC.md](RUBRIC.md).
> Mục tiêu cuối cùng: `06-lab-complete/` chạy `python check_production_ready.py` báo **`PASS 12/12`**, agent có **URL public**, và có **`BENCHMARK_REPORT.md`** kèm bằng chứng.

---

## Mục lục

1. [Tổng quan & bản đồ điểm](#1-tổng-quan--bản-đồ-điểm)
2. [CP0 — Chuẩn bị môi trường](#cp0--chuẩn-bị-môi-trường)
3. [CP1 — Part 1: Localhost vs Production](#cp1--part-1-localhost-vs-production)
4. [CP2 — Part 2: Docker](#cp2--part-2-docker)
5. [CP3 — Part 4: API Security](#cp3--part-4-api-security)
6. [CP4 — Part 5: Scaling & Reliability](#cp4--part-5-scaling--reliability)
7. [CP5 — Part 6: Final Project (60 điểm)](#cp5--part-6-final-project)
8. [CP6 — Part 3: Cloud Deployment](#cp6--part-3-cloud-deployment)
9. [CP7 — Part 7 Bước 1: Benchmark local](#cp7--part-7-bước-1-benchmark-local)
10. [CP8 — Part 7 Bước 2: Observability stack + nộp bài](#cp8--part-7-bước-2-observability-stack--nộp-bài)
11. [Checklist nộp bài & lỗi thường gặp](#checklist-nộp-bài--lỗi-thường-gặp)

---

## 1. Tổng quan & bản đồ điểm

### 1.1. Kết quả phải nộp (repo cá nhân, Public)

```
K5-<L3A|L3B>-DAY14-HoVaTen-MSSV-Deployment-Benchmark-Observability/
├── MISSION_ANSWERS.md          # Trả lời Part 1–5 + output check_production_ready.py + AI log
├── DEPLOYMENT.md               # URL public, lệnh test, biến môi trường đã đặt
├── BENCHMARK_REPORT.md         # Copy từ BENCHMARK_REPORT_TEMPLATE.md rồi điền
├── reports/                    # JSON của load test và eval (Part 7)
│   ├── load_v2_c1.json ... load_v2_c100.json
│   ├── load_v2_slow_0.json, load_v2_slow_0.03.json, load_v2_slow_0.1.json
│   ├── eval_v1.json, eval_v2.json, eval_v2_fixed.json
├── benchmark-results/          # CSV của Locust headless
│   ├── scale_1_stats.csv
│   └── scale_3_stats.csv
├── screenshots/
│   ├── dashboard.png  running.png  test.png                    # deploy (CP6)
│   └── grafana-dashboard.png  jaeger-slow-trace.png
│       jaeger-error-trace.png  prometheus-alert-firing.png     # Part 7 (CP8)
└── 06-lab-complete/            # Part 6 — code đã sửa hết TODO, PASS 12/12
```

### 1.2. Bản đồ điểm (tổng thô 120 → thang 100)

| Hạng mục | Điểm | Checkpoint | Bằng chứng |
|---|---:|---|---|
| Part 1 — Localhost vs Production | 8 | CP1 | `MISSION_ANSWERS.md` mục Part 1 |
| Part 2 — Docker | 8 | CP2 | `MISSION_ANSWERS.md` mục Part 2, số MB đo được |
| Part 4 — API Security | 8 | CP3 | mục Part 4, có output 401/200/429 |
| Part 5 — Scaling & Reliability | 8 | CP4 | mục Part 5 |
| Part 6 — Final Project | **60** | CP5, CP6 | `PASS 12/12`, URL chạy được, ảnh |
| Part 3 — Cloud Deployment | 8 | CP6 | URL public trả lời được |
| Part 7 (Load test / Eval / Observability / Tracing / Alerts) | 20 | CP7, CP8 | Report + JSON/CSV + ảnh |

**Đạt:** 70/100. **Chỉ PASS Part 6 khi chạy `check_production_ready.py` đầy đủ (có Docker)** — mục `⚠️` cũng tính là chưa đạt.

### 1.3. Thứ tự làm của lớp K5 (khác CODE_LAB.md)

- Rút ngắn Part 1, 2, 4, 5: **chạy ví dụ có sẵn** và trả lời câu hỏi, không viết lại code mẫu.
- **Part 3 (deploy) đưa ra sau Part 6**, deploy luôn agent Part 6.
- **Part 7 Bước 1** làm tại lớp; **Bước 2** (Docker stack) làm sau giờ lab.
- Thứ tự checkpoint: **CP1 → CP2 → CP3(Part 4) → CP4(Part 5) → CP5(Part 6) → CP6(Part 3) → CP7(Part 7.1) → CP8(Part 7.2)**.

### 1.4. Checklist tiến độ (đánh dấu khi xong từng checkpoint)

- [ ] **CP0** — Setup: repo đổi tên/Public, WSL2 (`posix`), Docker chạy. — ✅ Docker chạy + file nộp đã tạo; ⏳ còn cài WSL Ubuntu (`posix`) và xác nhận repo Public.
- [x] **CP1** — Part 1: ≥5 anti-pattern + bảng so sánh (MISSION_ANSWERS).
- [x] **CP2** — Part 2: 4 câu Dockerfile + size 2 image + stack compose.
- [x] **CP3** — Part 4: output 401/200/429 + giá trị cost guard.
- [x] **CP4** — Part 5: health/readiness, scale 3 instance, `test_stateless.py`.
- [ ] **CP5** — Part 6: code xong, checker **11/12 (40/40 checks)**; ⏳ `PASS 12/12` cần chạy lại trong WSL2 (Graceful shutdown SIGTERM).
- [x] **CP6** — Part 3: URL public (200/200/401/200) + `DEPLOYMENT.md` + ảnh. — Render live: https://k5-day14-agent-w71z.onrender.com
- [x] **CP7** — Part 7.1: JSON load/cú pháp + eval 23/23 + CI gate. — 10 file trong `reports/`, v2 fixed 100%.
- [x] **CP8** — Part 7.2: dashboard/trace/alerts + CSV scale + `BENCHMARK_REPORT.md`. — 4 ảnh observability, 3 chaos experiment, promtool PASS, down stack.
- [ ] **Nộp** — copy `reports/`, `benchmark-results/`, đủ 7 ảnh, repo Public, không có secret.

---

## CP0 — Chuẩn bị môi trường

Thời lượng: 10 phút. Mục tiêu: máy chạy được Python 3.11+ và Docker.

### 0.1. Yêu cầu

```bash
python --version          # phải >= 3.11
docker --version
docker compose version
git --version
```

### 0.2. Windows: **bắt buộc chạy Python trong WSL2**

Trên Windows, `check_production_ready.py` cần gửi SIGTERM để kiểm tra Graceful shutdown. Nếu chạy Python Windows (kể cả từ Git Bash), tiêu chí này luôn `⚠️` và **không bao giờ đạt PASS 12/12**.

1. Mở Docker Desktop → **Settings → Resources → WSL Integration** → bật tích hợp cho distro bạn dùng (Ubuntu).
2. Mở **Ubuntu (WSL2)** và kiểm tra:

```bash
python3 -c "import os; print(os.name)"   # phải in: posix
docker compose version                    # phải chạy được trong WSL2
```

Nếu `python3` chưa có:

```bash
sudo apt update && sudo apt install -y python3 python3-pip python3-venv
```

> Toàn bộ lệnh `python` trong tài liệu này, khi trên Windows, hãy hiểu là chạy trong WSL2 (`python3` nếu cần).

### 0.3. Fork & clone repo

1. Fork repo đề bài về tài khoản GitHub cá nhân.
2. **Settings → Repository name**, đổi tên theo mẫu:
   `K5-<L3A|L3B>-DAY14-HoVaTen-MSSV-Deployment-Benchmark-Observability`
   (họ tên viết liền, không dấu, viết hoa chữ cái đầu). Ví dụ: `K5-L3B-DAY14-NgoNgocHai-2A202603939-Deployment-Benchmark-Observability`.
3. Repo để **Public**.
4. Clone bản fork về máy và làm bài **trong bản fork**.

```bash
git clone git@github.com:<username>/<repo-name>.git
cd <repo-name>
```

### 0.4. Tạo các file nộp trống ngay từ đầu

```bash
touch MISSION_ANSWERS.md DEPLOYMENT.md
mkdir -p reports benchmark-results screenshots
cp -n 06-lab-complete/benchmark-observability/BENCHMARK_REPORT_TEMPLATE.md BENCHMARK_REPORT.md
```

- `-n` để **không ghi đè** nếu file đã có (theo CHECKPOINTS CP7).
- `MISSION_ANSWERS.md` nên có các mục: `## Part 1` … `## Part 5`, `## Part 6 — output check`, `## Part 3`, và `## AI log` ở cuối.

### 0.5. Xác nhận Docker

```bash
docker run --rm hello-world
```

Không có Docker thì vẫn làm được CP1, CP3, CP7 (phần local), nhưng CP2, CP5 (build image), CP8 và các mục Docker của `check_production_ready.py` sẽ `⚠️` → báo Lab Coach ngay.

> **Sản phẩm CP0:** repo đã đổi tên, clone về máy, `os.name == "posix"`, Docker chạy được.

### ✅ Checklist CP0

- [x] `python --version` ≥ 3.11 (3.12.10); `docker --version` (29.8.2), `docker compose version` (v5.5.1), `git --version` (2.56.0) đều chạy.
- [ ] Trên Windows: đã bật WSL Integration và `python -c "import os; print(os.name)"` in ra **`posix`**. — ⏳ **CÒN LẠI**: chưa có distro Ubuntu (`wsl --install -d Ubuntu-24.04` cần admin + có thể cần reboot).
- [x] Repo đã fork, **đổi đúng tên** theo mẫu và để **Public**. — ✅ đổi tên đúng (`NgoHai0804/K5-L3B-...`); ⏳ **cần xác nhận Public** (mở link ở cửa sổ ẩn danh).
- [x] Đã clone bản fork về máy và đang làm **trong bản fork**.
- [x] `docker run --rm hello-world` chạy thành công (Docker Desktop đã bật).
- [x] Đã tạo `MISSION_ANSWERS.md`, `DEPLOYMENT.md`, `BENCHMARK_REPORT.md`, `reports/`, `benchmark-results/`, `screenshots/`. (đã điền họ tên/MSSV/ngày vào `BENCHMARK_REPORT.md`)

---

## CP1 — Part 1: Localhost vs Production

Thời lượng: 20 phút. Mục tiêu: chỉ ra vì sao code "chạy trên laptop" chưa sẵn sàng production.

### 1.1. Exercise 1.1 — Tìm anti-patterns

Mở `01-localhost-vs-production/develop/app.py` và đọc. Tìm **ít nhất 5 vấn đề**. Gợi ý (đối chiếu từng dòng):

| # | Anti-pattern | Bằng chứng trong `develop/app.py` |
|---|---|---|
| 1 | **API key hardcode** | `OPENAI_API_KEY = "sk-hardcoded-fake-key-never-do-this"` (dòng 17), `DATABASE_URL` chứa `password123` (dòng 18) |
| 2 | **Log ra secret** | `print(f"[DEBUG] Using key: {OPENAI_API_KEY}")` (dòng 34) |
| 3 | **Print thay vì logging có cấu trúc** | nhiều `print()` (dòng 33, 34, 38) |
| 4 | **Không có health check** | không có `/health` |
| 5 | **Port cố định, bind localhost** | `host="localhost"`, `port=8000` (dòng 50–52) |
| 6 | **Debug/reload bật** | `reload=True` (dòng 53); `DEBUG = True` |
| 7 | **Không graceful shutdown** | không xử lý SIGTERM |

### 1.2. Exercise 1.2 — Chạy bản develop

> ⚠️ Bản develop nhận `question` qua **query param**, KHÔNG nhận JSON (gửi JSON sẽ bị 422).

```bash
cd 01-localhost-vs-production/develop
pip install -r requirements.txt
python app.py
```

Terminal khác:

```bash
curl -X POST "http://localhost:8000/ask?question=Hello"
```

Quan sát: nó chạy, nhưng có production-ready không? Dừng server bằng `Ctrl+C`.

### 1.3. Exercise 1.3 — So sánh với bản production

```bash
cd ../production
cp .env.example .env
pip install -r requirements.txt
python app.py
```

> Các bản dùng chung cổng 8000 → **tắt server cũ trước** khi bật bản mới.

Bản production nhận JSON:

```bash
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "Hello"}'
```

So sánh `develop/app.py` với `production/app.py` và điền bảng vào `MISSION_ANSWERS.md` (mục Part 1):

| Feature | Basic (develop) | Advanced (production) | Tại sao quan trọng? |
|---|---|---|---|
| Config | Hardcode trong code | `config.py` đọc env var | Cùng image chạy nhiều môi trường; không lộ secret |
| Health check | Không có | `GET /health` (liveness) + `GET /ready` | Platform biết khi nào restart / route traffic |
| Logging | `print()` | JSON logging (`json.dumps`) | Dễ parse, lọc, liên kết trace |
| Shutdown | Đột ngột | `lifespan` + SIGTERM handler | Không cắt ngang request đang chạy |
| Binding | `localhost` | `0.0.0.0` | Container nhận được kết nối từ ngoài |
| Port | Cứng 8000 | `settings.port` từ `PORT` | Railway/Render inject `PORT` |
| Debug/reload | `reload=True` | chỉ khi `DEBUG=true` | Không bật reload trong production |

> Trong `production/app.py`, tìm được anti-pattern #1 của develop đã được sửa: thay `OPENAI_API_KEY = "sk-..."` bằng `from config import settings` (dòng 24) — dùng config từ env.

> **Sản phẩm CP1:** mục Part 1 trong `MISSION_ANSWERS.md` gồm ≥5 anti-pattern, kết quả gọi bản develop, bảng so sánh có cột giải thích, và chỉ ra được 1 anti-pattern kèm dòng code.

### ✅ Checklist CP1

- [x] Tìm được **≥5 anti-pattern** trong `develop/app.py`, mỗi cái kèm dòng code minh hoạ (đã liệt kê 8 vấn đề).
- [x] Gọi được bản **develop** (`curl -X POST "http://localhost:8000/ask?question=Hello"`).
- [x] Gọi được bản **production** (body JSON, `/ask`).
- [x] Bảng so sánh develop/production có **cột "Tại sao quan trọng"** đầy đủ.
- [x] Chỉ ra **1 anti-pattern** trong develop mà production đã sửa, kèm dòng code cụ thể (dòng 24, 196-197).
- [x] Đã ghi tất cả vào mục **Part 1** của `MISSION_ANSWERS.md`.

---

## CP2 — Part 2: Docker

Thời lượng: 30 phút. Mục tiêu: đóng gói agent thành image nhỏ, chạy giống nhau ở mọi máy.

### 2.1. Exercise 2.1 — Đọc Dockerfile cơ bản

Mở `02-docker/develop/Dockerfile` và trả lời (ghi vào `MISSION_ANSWERS.md`):

1. **Base image:** `python:3.11` (full Python distribution ~1 GB).
2. **Working directory:** `/app` (`WORKDIR /app`).
3. **Tại sao `COPY requirements.txt` trước `COPY . .`?** Vì Docker build theo layer. Chỉ khi `requirements.txt` đổi mới cài lại deps; khi chỉ đổi code thì layer cài deps được cache → build nhanh hơn.
4. **CMD vs ENTRYPOINT:** `CMD` là lệnh mặc định, dễ bị override khi `docker run <image> <lệnh>`; `ENTRYPOINT` luôn chạy, `CMD` trở thành tham số mặc định của nó. Dùng `ENTRYPOINT` cho lệnh cố định, `CMD` cho tham số có thể thay.

### 2.2. Exercise 2.2 — Build & run bản develop

> ⚠️ **Build từ gốc repo** (không `cd` vào thư mục con), vì Dockerfile `COPY` theo đường dẫn tính từ gốc:

```bash
# đang ở gốc repo
docker build -f 02-docker/develop/Dockerfile -t my-agent:develop .
docker run -p 8000:8000 my-agent:develop
```

Test (develop nhận query param):

```bash
curl -X POST "http://localhost:8000/ask?question=What%20is%20Docker%3F"
```

Đo kích thước image:

```bash
docker images my-agent:develop
```

Ghi lại số MB.

### 2.3. Exercise 2.3 — Multi-stage build

```bash
docker build -f 02-docker/production/Dockerfile -t my-agent:advanced .
docker images | grep my-agent
```

Đọc `02-docker/production/Dockerfile` và trả lời:

- **Stage 1 (builder):** `python:3.11-slim`, cài build tools (`gcc`, `libpq-dev`) và dependencies bằng `pip install --user`.
- **Stage 2 (runtime):** `python:3.11-slim`, tạo **non-root user**, chỉ copy `.local` (site-packages) từ builder + source code → không mang theo compiler/build tools.
- **Tại sao nhỏ hơn:** stage cuối không chứa gcc, apt lists, cache pip; base slim thay vì full.

Điền vào `MISSION_ANSWERS.md` mục Part 2:

```
- Develop:    [X] MB  (my-agent:develop)
- Production: [Y] MB  (my-agent:advanced)
- Chênh lệch: [Z]%    = (X - Y) / X * 100
```

> Số MB phải là số **bạn đo được**, không chép từ README.

### 2.4. Exercise 2.4 — Docker Compose stack

```bash
cd 02-docker/production
touch .env.local        # bắt buộc: repo không có sẵn file này
docker compose up
```

> ⚠️ Cần file `.env.local` (để trống cũng được) vì `docker-compose.yml` khai báo `env_file: .env.local`.

Các service trong stack `02-docker/production/docker-compose.yml`:

```
Client ──▶ nginx (:80) ──▶ agent (FastAPI) ──┬──▶ redis (session/rate limit)
                                             └──▶ qdrant (vector DB cho RAG)
```

- `nginx`: reverse proxy + load balancer, cổng ngoài 80/443.
- `agent`: build từ `02-docker/production/Dockerfile` (target `runtime`), **không expose port trực tiếp**.
- `redis`: cache session & rate limiting.
- `qdrant`: vector DB.

Chúng giao tiếp qua network nội bộ `internal`; nginx route vào `agent`, agent gọi `redis`/`qdrant` qua DNS tên service.

Test qua nginx (cổng 80):

```bash
curl http://localhost/health
curl -X POST http://localhost/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "Explain microservices"}'
```

Dừng stack: `docker compose down`.

### 2.5. Debug container (nằm trong Checkpoint 2)

```bash
docker ps                        # lấy container id
docker logs <container_id>
docker exec -it <container_id> /bin/sh
```

> **Sản phẩm CP2:** mục Part 2 trong `MISSION_ANSWERS.md` gồm 4 câu trả lời Exercise 2.1, kết quả gọi container, kích thước 2 image + % chênh lệch, sơ đồ stack 2.4 và kết quả test qua nginx.

### ✅ Checklist CP2

- [x] Trả lời đủ **4 câu** của Exercise 2.1 (base image, workdir, thứ tự COPY, CMD vs ENTRYPOINT).
- [x] Build & chạy được `my-agent:develop`, gọi `/ask` (query param) thành công.
- [x] Đo size `my-agent:develop` (1590.5 MB) **và** `my-agent:advanced` (228.7 MB) bằng `docker images`.
- [x] Tính **% chênh lệch** = `(X − Y) / X × 100` = **85.6%** — số đo thực tế trên máy.
- [x] Vẽ được sơ đồ stack 2.4 (nginx → agent → redis/qdrant) + kết quả test qua nginx (`/health`, `/ask`).
- [x] Biết dùng `docker ps`, `docker logs <id>`, `docker exec -it <id> /bin/sh`.
- [x] Đã ghi tất cả vào mục **Part 2** của `MISSION_ANSWERS.md`.

---

## CP3 — Part 4: API Security

Thời lượng: 25 phút. Mục tiêu: chặn truy cập trái phép, gọi quá nhanh, tiêu quá ngân sách.

### 3.1. Exercise 4.1 — API Key authentication

> Bật bản develop bằng `AGENT_API_KEY=secret-key-123` để lệnh curl "có key" trong CODE_LAB.md khớp.

```bash
cd 04-api-gateway/develop
pip install -r requirements.txt
AGENT_API_KEY=secret-key-123 python app.py
```

Terminal khác — test (thêm `-i` để thấy mã HTTP):

```bash
# ❌ Không có key → 401
curl -i -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "Hello"}'

# ✅ Có key → 200
curl -i -X POST http://localhost:8000/ask \
  -H "X-API-Key: secret-key-123" \
  -H "Content-Type: application/json" \
  -d '{"question": "Hello"}'
```

Trả lời:

- **API key check ở đâu?** Trong `verify_api_key()` (dùng `APIKeyHeader(name="X-API-Key", auto_error=False)`), inject vào `/ask` qua `Depends(verify_api_key)`.
- **Sai/thiếu key?** thiếu → `401 Missing API key`; sai → `403 Invalid API key`.
- **Rotate key?** đổi biến môi trường `AGENT_API_KEY` (thay vì hardcode), restart service; trên cloud set lại env và redeploy.

### 3.2. Exercise 4.2 — JWT authentication (Advanced)

> Tắt bản develop trước (cùng cổng 8000). Cài requirements của thư mục production.

```bash
cd 04-api-gateway/production
pip install -r requirements.txt
python app.py
```

> ⚠️ **Khác CODE_LAB.md:** endpoint là `POST /auth/token` (không phải `/token`), tài khoản là **`student` / `demo123`** (không phải `admin`/`secret`). Tài khoản `student` giới hạn **10 request/phút**.

Lấy token:

```bash
curl -X POST http://localhost:8000/auth/token \
  -H "Content-Type: application/json" \
  -d '{"username": "student", "password": "demo123"}'
```

Dùng token (che token khi dán vào bài):

```bash
TOKEN="<access_token_từ_bước_trên>"
curl -i -X POST http://localhost:8000/ask \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"question": "Explain JWT"}'
```

### 3.3. Exercise 4.3 — Rate limiting

Đọc `04-api-gateway/production/rate_limiter.py` và trả lời: algorithm (sliding window theo cửa sổ thời gian), limit (`student`: 10 req/phút, `teacher`: 100), cách bypass (role `admin` dùng limiter khác).

Test (dùng token vừa lấy):

```bash
for i in $(seq 1 20); do
  curl -i -s -o /dev/null -w "%{http_code}\n" -X POST http://localhost:8000/ask \
    -H "Authorization: Bearer $TOKEN" \
    -H "Content-Type: application/json" \
    -d "{\"question\": \"Test $i\"}"
done
```

Quan sát: các request đầu `200`, sau 10 request sẽ thấy `429`.

### 3.4. Exercise 4.4 — Cost guard

Đọc `04-api-gateway/production/cost_guard.py`, giải thích cách làm (budget theo user/ngày, track spending, trả 402 khi vượt). Nếu tự implement, tham khảo Solution trong [CODE_LAB.md Part 4](CODE_LAB.md).

> **Sản phẩm CP3:** mục Part 4 trong `MISSION_ANSWERS.md` — dán output `curl -i` của các trường hợp **401 / 200 / 429** (che token) và giải thích cost guard.

### ✅ Checklist CP3

- [x] Dán output `curl -i` **401** (thiếu key) và **200** (đúng key) của bản develop (thêm cả 403 key sai).
- [x] Lấy được **JWT token** ở `POST /auth/token` với `student` / `demo123`.
- [x] Gọi `/ask` với `Authorization: Bearer <token>` thành công (200).
- [x] Vòng lặp curl thấy được **429** (từ request thứ 10 với tài khoản `student`).
- [x] Giải thích được rate limit bảo vệ tốc độ, cost guard bảo vệ tiền (cần cả hai).
- [x] Đã che token trước khi dán, và ghi vào mục **Part 4** của `MISSION_ANSWERS.md`.

---

## CP4 — Part 5: Scaling & Reliability

Thời lượng: 20 phút.

### 4.1. Exercise 5.1 — Health checks

Mở `05-scaling-reliability/develop/app.py`. Đọc `GET /health` (liveness) và `GET /ready` (readiness). Điểm khác biệt:

- **`/health` (liveness):** process còn sống → 200. Fail → platform **restart** container.
- **`/ready` (readiness):** sẵn sàng nhận traffic (đã connect dependency) → 200, chưa sẵn sàng → 503. Fail → load balancer **ngừng route** nhưng **không restart**.

```bash
cd 05-scaling-reliability/develop
pip install -r requirements.txt
python app.py
# terminal khác
curl http://localhost:8000/health
curl http://localhost:8000/ready
```

### 4.2. Exercise 5.2 — Graceful shutdown

Trong `develop/app.py`, xem `lifespan` (chờ `_in_flight_requests` về 0) và `handle_sigterm`. Giải thích: khi nhận SIGTERM, uvicorn ngừng nhận request mới, đợi request đang chạy xong, đóng connection rồi thoát (exit code 0).

### 4.3. Exercise 5.3 — Stateless design

Giải thích: state (conversation history) phải lưu trong **Redis**, không lưu dict trong RAM, vì khi scale ra nhiều instance mỗi instance có memory riêng → request rơi vào instance khác sẽ mất state.

### 4.4. Exercise 5.4 — Load balancing (stack production)

> ⚠️ **Khác CODE_LAB.md:** stack trong `05-scaling-reliability/production/` mở cổng **8080**, endpoint là **`POST /chat`** (không phải cổng 80 và `/ask`).

```bash
cd 05-scaling-reliability/production
touch .env.local          # nếu chưa có
docker compose -p k5-day14-scaling up -d --build --scale agent=3
docker compose -p k5-day14-scaling ps
```

> Phải dùng `-p k5-day14-scaling` vì ba thư mục tên `production` (02, 05, 06/benchmark) sẽ trùng tên project/image nếu không đặt prefix.

Test qua nginx (cổng 8080):

```bash
for i in $(seq 1 10); do
  curl -s -i -X POST http://localhost:8080/chat \
    -H "Content-Type: application/json" \
    -d "{\"question\": \"Request $i\"}" | grep -i "X-Served-By"
done
docker compose -p k5-day14-scaling logs agent
```

Quan sát: `X-Served-By` đổi giữa các instance → nginx chia round-robin.

### 4.5. Exercise 5.5 — Test stateless

```bash
python test_stateless.py
```

Script gửi 5 câu trong cùng một session rồi đọc history (không tự tắt instance). Kết quả mong đợi: nhiều instance phục vụ nhưng history vẫn đầy đủ vì lưu trong Redis.

Dọn stack:

```bash
docker compose -p k5-day14-scaling down
```

> **Sản phẩm CP4:** mục Part 5 trong `MISSION_ANSWERS.md`, giải thích liveness/readiness, vì sao RAM-hosting hỏng khi scale, kết quả `test_stateless.py`.

### ✅ Checklist CP4

- [x] Giải thích được **liveness (`/health`)** khác **readiness (`/ready`)** ở đâu.
- [x] Giải thích được graceful shutdown (chờ request in-flight rồi thoát, exit code 0).
- [x] Giải thích được vì sao state trong RAM hỏng khi chạy nhiều instance.
- [x] `docker compose -p k5-day14-scaling up -d --build --scale agent=3` chạy, thấy `X-Served-By` **đổi giữa các instance** (3 IP `.3/.4/.5`).
- [x] `python test_stateless.py` → history còn nguyên (10 messages) dù 3 instance phục vụ.
- [x] Đã `docker compose -p k5-day14-scaling down` để trả cổng.
- [x] Đã ghi tất cả vào mục **Part 5** của `MISSION_ANSWERS.md`.

---

## CP5 — Part 6: Final Project

Thời lượng: 60 phút. Đây là phần nhiều điểm nhất (60/120). **Làm ngay trong `06-lab-complete/`.**

### 5.1. Hiểu "hợp đồng" script chấm (đọc kỹ trước khi code)

`check_production_ready.py` kiểm tra **12 tiêu chí** theo 3 lớp (tĩnh / runtime / Docker). Chi tiết hợp đồng nằm ở [06-lab-complete/README.md](06-lab-complete/README.md) mục *Script chấm dựa vào những tiêu chí dưới đây*. Tóm tắt điều **bắt buộc**:

| Hạng mục | Yêu cầu script chấm |
|---|---|
| Entrypoint | `app/main.py` có biến `app`, chạy `uvicorn app.main:app --workers 2` |
| `/health` | Luôn **200** khi process chạy (kể cả Redis chết) |
| `/ready` | **200** khi OK; **503** khi Redis (`REDIS_URL`) không kết nối được |
| `POST /ask` | Body JSON `{"question": "..."}` → **200** |
| API key | Header `X-API-Key` trùng `AGENT_API_KEY`; thiếu/sai → **401** |
| Rate limit | Vượt `RATE_LIMIT_PER_MINUTE`/60s → **429** + `Retry-After`; state trong **Redis** (restart vẫn còn) |
| Cost guard | Tổng cost ≥ `DAILY_BUDGET_USD` → **402** |
| Env | Đọc `AGENT_API_KEY, REDIS_URL, RATE_LIMIT_PER_MINUTE, DAILY_BUDGET_USD, PORT, ENVIRONMENT`; `.env.example` đủ |
| Log | Mỗi dòng log app là **1 JSON object hợp lệ** |
| Graceful shutdown | SIGTERM lúc có request → request vẫn 200, exit code 0; `docker stop` < 10s |
| Docker image | ≥2 `FROM`, base slim, user non-root, `HEALTHCHECK`, < 500 MB, **CMD dùng `${PORT:-8000}`**, uvicorn PID 1; container chạy được **không có Redis** |
| Compose | service agent build từ Dockerfile + service `redis:*`; agent có `REDIS_URL` + `depends_on` |
| `.dockerignore` | Loại trừ `.env`, `__pycache__`, `venv` |
| Deploy config | `railway.toml` (`builder="DOCKERFILE"`, `healthcheckPath="/health"`) hoặc `render.yaml` |
| `.env` trong `.gitignore` | Có (repo root đã có sẵn) |
| Không hard-code secret | Không có pattern như `sk-...`, `password123` |

Những điểm **dễ mất điểm** đã được script xử lý cứng:
- Script chạy với `RATE_LIMIT_PER_MINUTE=5`, `DAILY_BUDGET_USD=1000` (lần 1), `AGENT_API_KEY` **ngẫu nhiên**, `ENVIRONMENT=staging`.
- `MAX_BURST=40` request để chắc chắn thấy 429 (đủ cả khi bạn hardcode 10–20/phút).
- Script **restart** agent để kiểm tra rate-limit state còn không → **bắt buộc dùng Redis**, không dùng dict.

### 5.2. Step 1 — Mở bản khung và chạy kiểm tra tĩnh

```bash
cd 06-lab-complete
pip install -r requirements.txt
python check_production_ready.py --static-only    # xem đang ❌ chỗ nào
```

Chạy lại lệnh này **sau mỗi bước** để theo dõi tiến độ.

Thứ tự gợi ý (theo 06-lab-complete/README.md):
`/health` → `config.py` → log JSON → `auth.py` → `redis_client.py` + `/ready` → `rate_limiter.py` → `cost_guard.py` → graceful shutdown → `Dockerfile` + `.dockerignore` → `docker-compose.yml` → `railway.toml`/`render.yaml`.

### 5.3. Step 2 — `app/config.py` (tiêu chí 9)

Đọc cấu hình từ biến môi trường, không hardcode secret:

```python
import os
from dataclasses import dataclass


@dataclass
class Settings:
    port: int = int(os.getenv("PORT", "8000"))
    environment: str = os.getenv("ENVIRONMENT", "development")
    agent_api_key: str = os.getenv("AGENT_API_KEY", "")
    redis_url: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    rate_limit_per_minute: int = int(os.getenv("RATE_LIMIT_PER_MINUTE", "10"))
    daily_budget_usd: float = float(
        os.getenv("DAILY_BUDGET_USD", os.getenv("MONTHLY_BUDGET_USD", "1.0"))
    )


settings = Settings()
```

Cập nhật `.env.example` (liệt kê đủ, **không** ghi secret thật):

```
PORT=8000
ENVIRONMENT=development
AGENT_API_KEY=change-me-in-production
REDIS_URL=redis://localhost:6379/0
RATE_LIMIT_PER_MINUTE=10
DAILY_BUDGET_USD=1.0
```

> Script chấm chỉ cần thấy `os.getenv` trong `config.py`, và `.env.example` có đủ `AGENT_API_KEY`, `REDIS_URL`, `RATE_LIMIT_PER_MINUTE`, và `DAILY_BUDGET_USD` (hoặc `MONTHLY_BUDGET_USD`).

### 5.4. Step 3 — `app/redis_client.py` (tiêu chí 5)

App phải **khởi động được khi Redis chưa sẵn sàng** → không ping lúc import (client Redis của `redis-py` là lazy, không connect ngay).

```python
import redis

from app.config import settings

r = redis.from_url(
    settings.redis_url,
    decode_responses=True,
    socket_connect_timeout=1,
    socket_timeout=1,
)


def redis_healthy() -> bool:
    try:
        return bool(r.ping())
    except Exception:
        return False
```

### 5.5. Step 4 — `app/auth.py` (tiêu chí 6)

Dùng `auto_error=False` rồi **tự trả 401** (nếu để header bắt buộc, FastAPI trả 422 khi thiếu header → không đạt):

```python
from fastapi import HTTPException, Security
from fastapi.security.api_key import APIKeyHeader

from app.config import settings

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def verify_api_key(api_key: str = Security(api_key_header)) -> str:
    if not api_key or api_key != settings.agent_api_key:
        raise HTTPException(status_code=401, detail="Invalid or missing API key")
    return api_key
```

### 5.6. Step 5 — `app/rate_limiter.py` (tiêu chí 7)

Sliding window 60s bằng **Redis sorted set** (state trong Redis → restart vẫn còn):

```python
import time
import uuid

from fastapi import HTTPException

from app.config import settings
from app.redis_client import r


def check_rate_limit(key: str) -> None:
    now = time.time()
    window_start = now - 60
    redis_key = f"ratelimit:{key}"

    pipe = r.pipeline()
    pipe.zremrangebyscore(redis_key, 0, window_start)   # xoá request cũ
    pipe.zcard(redis_key)                                # đếm trong cửa sổ
    _, count = pipe.execute()

    if count >= settings.rate_limit_per_minute:
        raise HTTPException(
            status_code=429,
            detail="Rate limit exceeded",
            headers={"Retry-After": "60"},
        )

    pipe = r.pipeline()
    pipe.zadd(redis_key, {f"{now}:{uuid.uuid4().hex}": now})   # member phải UNIQUE
    pipe.expire(redis_key, 60)
    pipe.execute()
```

### 5.7. Step 6 — `app/cost_guard.py` (tiêu chí 8)

```python
from fastapi import HTTPException

from app.config import settings
from app.redis_client import r

PRICE_INPUT_PER_1K = 0.00015
PRICE_OUTPUT_PER_1K = 0.0006

_TOTAL_KEY = "cost:total"


def check_budget() -> None:
    """Gọi TRƯỚC khi gọi LLM. Hết budget → 402."""
    current = float(r.get(_TOTAL_KEY) or 0)
    if current >= settings.daily_budget_usd:
        raise HTTPException(status_code=402, detail="Budget exceeded")


def record_cost(input_tokens: int, output_tokens: int) -> float:
    """Gọi SAU khi gọi LLM. Cộng chi phí vào Redis, trả về chi phí request."""
    cost = (input_tokens / 1000) * PRICE_INPUT_PER_1K + (output_tokens / 1000) * PRICE_OUTPUT_PER_1K
    r.incrbyfloat(_TOTAL_KEY, cost)
    return cost
```

> Lưu ý logic: `check_budget()` chạy **trước** LLM, `record_cost()` chạy **sau**. Với budget gần 0 (script đặt `0.000001`), request đầu tiên qua được rồi cộng cost, request thứ hai sẽ bị 402.

### 5.8. Step 7 — `app/main.py` (tiêu chí 4, 5, 6, 7, 8, 10, 11)

Ghép tất cả lại. Dưới đây là bản tham khảo hoàn chỉnh:

```python
import json
import logging
import time
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import Depends, FastAPI, HTTPException, Request
from pydantic import BaseModel, Field

from app.auth import verify_api_key
from app.config import settings
from app.cost_guard import check_budget, record_cost
from app.rate_limiter import check_rate_limit
from app.redis_client import redis_healthy
from utils.mock_llm import ask as llm_ask


# ── Structured JSON logging (tiêu chí 10) ─────────────────────────
class JsonFormatter(logging.Formatter):
    def format(self, record):
        payload = {
            "ts": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        for key, value in getattr(record, "extra_fields", {}).items():
            payload[key] = value
        if record.exc_info:
            payload["exc_info"] = self.formatException(record.exc_info)
        return json.dumps(payload, ensure_ascii=False)


handler = logging.StreamHandler()
handler.setFormatter(JsonFormatter())
logging.basicConfig(level=logging.INFO, handlers=[handler])
logger = logging.getLogger("agent")


# ── Lifespan: log startup/shutdown (tiêu chí 11) ──────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(json.dumps({"event": "startup", "environment": settings.environment}))
    yield
    logger.info(json.dumps({"event": "shutdown"}))


app = FastAPI(title="Production AI Agent", lifespan=lifespan)


# ── Log mỗi request, giữ mọi dòng log là JSON hợp lệ ──────────────
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    logger.info(json.dumps({
        "event": "request",
        "method": request.method,
        "path": request.url.path,
        "status": response.status_code,
        "ms": round((time.perf_counter() - start) * 1000, 1),
    }, ensure_ascii=False))
    return response


class AskRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=2000)
    user_id: str | None = None


# ── Health / Readiness (tiêu chí 4, 5) ────────────────────────────
@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/ready")
def ready():
    if not redis_healthy():
        raise HTTPException(status_code=503, detail="Redis not ready")
    return {"status": "ready"}


# ── /ask: auth → rate limit → cost → LLM → record (tiêu chí 6,7,8) ─
@app.post("/ask")
def ask(body: AskRequest, api_key: str = Depends(verify_api_key)):
    check_rate_limit(api_key)
    check_budget()

    input_tokens = max(1, len(body.question) // 4)
    answer = llm_ask(body.question)
    output_tokens = max(1, len(answer) // 4)
    cost = record_cost(input_tokens, output_tokens)

    return {"question": body.question, "answer": answer, "cost_usd": cost}
```

**Vì sao `/health` không check Redis mà `/ready` check?** Liveness chỉ hỏi "process còn sống không" (Redis chết không nên restart cả agent); readiness hỏi "có phục vụ được không" (Redis chết → tạm ngừng nhận traffic).

**Graceful shutdown:** Ở đây không tự đăng ký signal handler — `uvicorn` đã xử lý SIGTERM và gọi `lifespan` shutdown. Nếu bạn **có** đăng ký handler riêng, **phải gọi lại handler cũ**:

```python
_previous = signal.getsignal(signal.SIGTERM)

def _on_sigterm(signum, frame):
    logger.info(json.dumps({"event": "sigterm"}))
    if callable(_previous):
        _previous(signum, frame)   # KHÔNG gọi lại → uvicorn không bao giờ tắt

signal.signal(signal.SIGTERM, _on_sigterm)
```

### 5.9. Step 8 — `Dockerfile` + `.dockerignore` (tiêu chí 1, 3)

`Dockerfile` (multi-stage, slim, non-root, HEALTHCHECK, `${PORT:-8000}`, uvicorn PID 1):

```dockerfile
# ── Stage 1: builder — cài dependencies ──────────────────────────
FROM python:3.11-slim AS builder
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# ── Stage 2: runtime — chỉ copy kết quả ──────────────────────────
FROM python:3.11-slim AS runtime
RUN groupadd -r appuser && useradd -r -g appuser -m appuser
WORKDIR /app
COPY --from=builder /install /usr/local
COPY app ./app
COPY utils ./utils
RUN chown -R appuser:appuser /app
USER appuser
ENV PYTHONPATH=/app
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')" || exit 1
CMD ["sh", "-c", "exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000} --workers 2"]
```

> Nếu bạn cài bằng `pip install --user` ở builder rồi copy sang `/home/<user>/.local`, **nhớ `ENV PYTHONUSERBASE=/home/<user>/.local`**, nếu không user non-root không thấy package và container crash ngay. Cách `--prefix=/install` ở trên tránh được vấn đề đó.

`.dockerignore`:

```
.env
.env.*
!.env.example
__pycache__/
*.pyc
venv/
.venv/
.git/
.gitignore
*.md
benchmark-observability/
check_production_ready.py
```

### 5.10. Step 9 — `docker-compose.yml` (tiêu chí 2)

```yaml
services:
  agent:
    build: .
    ports:
      - "8000:8000"
    environment:
      - REDIS_URL=redis://redis:6379/0
      - PORT=8000
      - AGENT_API_KEY=${AGENT_API_KEY:-dev-key}
    env_file:
      - path: .env
        required: false
    depends_on:
      - redis

  redis:
    image: redis:7-alpine
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 3s
      retries: 3
```

> `required: false` để `docker compose up` vẫn chạy khi chưa có `.env`. Nếu Docker Compose của bạn quá cũ không hỗ trợ cú pháp này, có thể bỏ hẳn `env_file` (script chấm chỉ cần `REDIS_URL` + `depends_on`).

**Mở rộng (không chấm điểm):** thêm Nginx làm load balancer và chạy `docker compose up --scale agent=3`.

### 5.11. Step 10 — `railway.toml` / `render.yaml` (tiêu chí 12)

`railway.toml`:

```toml
[build]
builder = "DOCKERFILE"

[deploy]
healthcheckPath = "/health"
healthcheckTimeout = 30
restartPolicyType = "ON_FAILURE"
restartPolicyMaxRetries = 3
```

(Tùy chọn) `render.yaml`:

```yaml
services:
  - type: web
    name: agent
    runtime: docker
    healthCheckPath: /health
    envVars:
      - key: AGENT_API_KEY
        generateValue: true
      - key: REDIS_URL
        sync: false
      - key: RATE_LIMIT_PER_MINUTE
        value: "10"
      - key: DAILY_BUDGET_USD
        value: "1.0"
```

> **Lưu ý:** script chấm kiểm tra *cả hai* file nếu cả hai có nội dung. Nếu chỉ dùng Railway, hãy để `render.yaml` **chỉ toàn comment** (đúng như bản khung), ngược lại phải viết đúng. `render.yaml` không được ghi secret thẳng (phải dùng `generateValue`/`sync: false`).

### 5.12. Step 11 — Test local & chạy kiểm tra

```bash
docker compose up --build -d
curl http://localhost:8000/health
curl http://localhost:8000/ready
curl -X POST http://localhost:8000/ask \
  -H "X-API-Key: dev-key" -H "Content-Type: application/json" \
  -d '{"question": "Hello"}'
docker compose down
```

Chạy script chấm (từ `06-lab-complete/`, **có Docker**):

```bash
python check_production_ready.py                 # đầy đủ — lần đầu build image mất vài phút
python check_production_ready.py --skip-docker   # nhanh khi đang làm
python check_production_ready.py --static-only   # chỉ đọc file
```

Mục tiêu: dòng cuối in **`🎉 PASS 12/12 — PRODUCTION READY!`**. Dán phần `📋 Checklist Deliverable` của output vào `MISSION_ANSWERS.md`.

**Xử lý lỗi thường gặp của script:**

| Triệu chứng | Nguyên nhân & cách sửa |
|---|---|
| Graceful shutdown ⚠️ | Đang chạy Python Windows → chuyển sang WSL2 (`os.name == "posix"`) |
| `/ready` không 503 khi Redis down | `ready()` chưa gọi `redis_healthy()` |
| Rate limit 429 nhưng restart mất | State đang ở dict RAM → chuyển sang Redis |
| Auth thiếu key trả 422 | Đang để header bắt buộc → dùng `APIKeyHeader(..., auto_error=False)` rồi tự trả 401 |
| Docker image > 500 MB / không non-root | Chưa multi-stage / chưa `USER` non-root |
| Không thấy dòng log JSON | Chưa cấu hình formatter `json.dumps`, hoặc log đều là text |
| Container crash khi chạy | User non-root không thấy package (thiếu `PYTHONUSERBASE`/`--prefix`) |

> **Sản phẩm CP5:** `PASS 12/12` + output dán vào `MISSION_ANSWERS.md`.

### ✅ Checklist CP5 — đối chiếu 12 tiêu chí

- [x] **Dockerfile** multi-stage (≥2 `FROM`), base slim, user non-root, có `HEALTHCHECK`, image < 500 MB (238 MB).
- [x] **docker-compose.yml** có service agent (build) + service `redis:*` (`REDIS_URL` + `depends_on`).
- [x] **`.dockerignore`** loại trừ `.env`, `__pycache__`, `venv`.
- [x] **`GET /health`** luôn 200 (kể cả Redis chết).
- [x] **`GET /ready`** 200 khi OK; **503** khi Redis không kết nối được.
- [x] **API Key** (`X-API-Key`): thiếu/sai → 401; đúng → 200.
- [x] **Rate limiting**: vượt → 429; **restart agent vẫn bị 429** (state trong Redis).
- [x] **Cost guard**: budget gần 0 → 402.
- [x] **Config từ env**: `config.py` đọc env, `.env.example` đủ biến, `.env` trong `.gitignore`, không hard-code secret.
- [x] **Structured logging**: mọi dòng log của app là JSON hợp lệ (12 dòng JSON).
- [ ] **Graceful shutdown**: Docker `docker stop` **đã đạt** (exit 0, 0.8s); phần SIGTERM runtime `⚠️` **chỉ vì chạy Python trên Windows** → ⏳ cần chạy lại trong **WSL2** để ✅.
- [x] **Public URL ready**: `railway.toml` hợp lệ; CMD dùng `${PORT:-8000}`.
- [ ] Chạy **`python check_production_ready.py`** (đầy đủ, có Docker): hiện **11/12 (40/40 checks)**, còn `Graceful shutdown` ⚠️. ⏳ Chạy lại trong **WSL2** để đạt **`🎉 PASS 12/12`**.
- [x] Dán phần `📋 Checklist Deliverable` của output vào `MISSION_ANSWERS.md`.
- [x] **Không** sửa `check_production_ready.py`; **không** commit `.env`.

---

## CP6 — Part 3: Cloud Deployment

Thời lượng: 25 phút. **Deploy chính agent Part 6** (không deploy app mẫu `03-cloud-deployment/`).

> ⚠️ **Khác CODE_LAB.md:** bỏ các lệnh `cd ../../03-cloud-deployment/...`; chạy trong `06-lab-complete/`. Agent cần **Redis trên cloud**.

### 6.1. Chuẩn bị Redis trên cloud

Agent Part 6 cần Redis cho rate limit/cost guard. Chọn 1 trong các cách:

- **Railway:** tạo thêm một service Redis (Add → Database → Redis), rồi copy `REDIS_URL` mà Railway cấp.
- **Render:** khai báo service `type: redis` trong `render.yaml` (bản mẫu ở `03-cloud-deployment/render/render.yaml`), hoặc tạo Redis add-on trong Dashboard.
- Nền tảng khác (Upstash Redis free...): lấy `REDIS_URL` dạng `rediss://...`.

### 6.2. Exercise 3.1 — Deploy Railway (khuyến nghị)

```bash
npm i -g @railway/cli       # cần Node.js
railway login               # mở browser
cd 06-lab-complete
railway init                # tạo project trong thư mục 06-lab-complete
railway variables set AGENT_API_KEY=my-secret-key
railway variables set REDIS_URL=redis://<redis-host>:6379/0
railway variables set RATE_LIMIT_PER_MINUTE=10
railway variables set DAILY_BUDGET_USD=1.0
railway variables set ENVIRONMENT=production
railway up
railway domain              # nhận public URL
```

> Railway tự inject `PORT`; app phải lắng nghe `${PORT:-8000}` (đã làm ở Dockerfile CP5).

### 6.3. Exercise 3.2 — Deploy Render (đã chọn nền tảng chính)

`06-lab-complete/render.yaml` đã được viết sẵn: 1 web service (`runtime: docker`, `healthCheckPath: /health`) + 1 **Render Key Value** (`type: keyvalue`, `ipAllowList: []`), tự wire `REDIS_URL` qua `fromService`. `AGENT_API_KEY` dùng `generateValue: true` (Render tự sinh, không ghi secret vào file).

Các bước:

1. Commit & push code lên GitHub (repo Public).
2. Vào [render.com](https://render.com) → **Sign up** (đăng nhập bằng GitHub) → **New → Blueprint**.
3. Chọn repo này. Nếu Render không tự thấy file, đặt **Blueprint Path** = `06-lab-complete/render.yaml`.
4. Kiểm tra 2 resource Render dựng ra: `k5-day14-agent` (web) + `k5-day14-cache` (Key Value). Bấm **Apply/Deploy**.
5. Chờ build xong (lần đầu vài phút). Nếu plan `free` của Key Value không được chấp nhận, đổi `plan` trong file rồi Apply lại.
6. Lấy **URL** (`https://k5-day14-agent.onrender.com`) và giá trị `AGENT_API_KEY` trong tab **Environment** của service.
7. Test 4 lệnh ở mục 6.5 với `BASE=<URL Render>`; chụp `dashboard.png`, `running.png`, `test.png`; điền URL vào `DEPLOYMENT.md` và `MISSION_ANSWERS.md` Part 3.

> Không dùng `sync: false` cho `AGENT_API_KEY` vì `generateValue: true` tiện hơn (Render tự sinh). Nếu muốn tự đặt key, dùng `sync: false` rồi điền trong dashboard — nhưng **không** ghi giá trị thẳng vào `render.yaml`.

### 6.4. Exercise 3.3 — Đọc Cloud Run config (1 điểm, không deploy)

Đọc `03-cloud-deployment/production-cloud-run/cloudbuild.yaml` và `service.yaml`, viết **3–5 dòng** vào `MISSION_ANSWERS.md` mô tả pipeline: `test (pytest) → build docker image (tag theo $COMMIT_SHA) → push lên GCR → deploy Cloud Run (region, min/max instances, secret từ Secret Manager)`. `service.yaml` khai báo Knative Service với `minScale`/`maxScale`, `containerConcurrency`, `livenessProbe /health`, `startupProbe /ready`.

### 6.5. Tự kiểm tra URL public (4 lệnh của CP6)

```bash
BASE=https://k5-day14-agent.onrender.com     # ← URL Render của bạn
AGENT_API_KEY=<giá trị AGENT_API_KEY trên Render>

curl -sS -o /dev/null -w '%{http_code}\n' "$BASE/health"    # 200
curl -sS -o /dev/null -w '%{http_code}\n' "$BASE/ready"     # 200
curl -sS -o /dev/null -w '%{http_code}\n' -X POST "$BASE/ask" \
  -H 'Content-Type: application/json' -d '{"question":"Hello"}'                                   # 401
curl -sS -o /dev/null -w '%{http_code}\n' -X POST "$BASE/ask" \
  -H 'Content-Type: application/json' -H "X-API-Key: $AGENT_API_KEY" -d '{"question":"Hello"}'      # 200
```

Chụp ảnh dashboard/running/test vào `screenshots/` và điền `DEPLOYMENT.md`.

> **Sản phẩm CP6:** `DEPLOYMENT.md` có URL chạy đúng 4 lệnh; `screenshots/dashboard.png, running.png, test.png`; mục Part 3 trong `MISSION_ANSWERS.md` (URL + so sánh `railway.toml` vs `render.yaml` + mô tả pipeline Cloud Run).

### ✅ Checklist CP6

- [x] Đã tạo **Redis trên cloud** (`k5-day14-cache`, Render Key Value) và đặt `REDIS_URL` cho service agent.
- [x] Deploy thành công agent Part 6, có **URL public**: https://k5-day14-agent-w71z.onrender.com
- [x] `GET /health` → **200**, `GET /ready` → **200** (chứng tỏ Redis OK).
- [x] `POST /ask` không key → **401**, có `X-API-Key` đúng → **200**.
- [x] `AGENT_API_KEY` đặt bằng **biến môi trường trên nền tảng**, không ghi trong code.
- [x] `DEPLOYMENT.md` điền đủ (URL, platform, lệnh test, env đã đặt).
- [x] Đã chụp `screenshots/dashboard.png`, `running.png`, `test.png`.
- [x] `MISSION_ANSWERS.md` Part 3: URL + so sánh `railway.toml` vs `render.yaml` + **3–5 dòng** mô tả pipeline Cloud Run (Exercise 3.3).

---

## CP7 — Part 7 Bước 1: Benchmark local

Thời lượng: 45 phút. Chạy trong `06-lab-complete/benchmark-observability/develop/`. Không cần Docker.

### 7.1. Chạy 2 phiên bản agent

```bash
cd 06-lab-complete/benchmark-observability/develop
pip install -r requirements.txt

# Terminal 1 — agent v1 (không retrieval), cổng 8001
AGENT_VERSION=v1 PORT=8001 python app.py

# Terminal 2 — agent v2 (có retrieval), cổng 8002
AGENT_VERSION=v2 PORT=8002 python app.py
```

Thử gọi & xem metrics (Terminal 3):

```bash
curl -s -X POST http://localhost:8002/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "Prometheus thu thập metrics như thế nào?"}'
curl -s http://localhost:8002/metrics | grep -v "^#"
```

### 7.2. Exercise 7.1 — Đọc metrics

1. Tìm 1 ví dụ mỗi loại metric trong output `/metrics`:
   - **Counter:** `http_requests_total{...}`, `llm_tokens_total{...}` (chỉ tăng).
   - **Gauge:** `agent_in_flight_requests` (lên xuống).
   - **Histogram:** `http_request_duration_seconds_bucket{le="0.2",...}` (chia bucket để tính percentile).
2. Vì sao middleware `observe_requests` dùng `route.path` thay vì URL thật? Nếu dùng URL thật, bot quét `/wp-admin`, `/.env`, `/a1b2c3`... sẽ tạo **vô số label value** → cardinality bùng nổ → Prometheus hết RAM.

**Nhiệm vụ:** thêm metric `agent_question_length_chars` (Histogram). Trong `app.py`:

```python
QUESTION_LENGTH = Histogram(
    "agent_question_length_chars", "Độ dài câu hỏi (ký tự)",
    buckets=(20, 50, 100, 200, 500, 1000, 2000),
)
# trong endpoint ask(), trước khi gọi LLM:
QUESTION_LENGTH.observe(len(body.question))
```

> Dùng Histogram chứ **không** dùng label `length=...` — độ dài có vô số giá trị, làm label sẽ nổ cardinality.

### 7.3. Exercise 7.2 — Load test & SLO

Chạy 4 mức concurrency (mỗi mức 1 file, đúng theo CHECKPOINTS CP7):

```bash
for c in 1 10 50 100; do
  python load_test.py --url http://localhost:8002 --requests 300 --concurrency "$c" \
    --out "reports/load_v2_c${c}.json"
done
```

So sánh `MOCK_SLOW_RATE` — tắt/bật lại agent v2 rồi chạy cùng `--requests 300 --concurrency 20`:

```bash
# MOCK_SLOW_RATE=0
MOCK_SLOW_RATE=0 AGENT_VERSION=v2 PORT=8002 python app.py
python load_test.py --url http://localhost:8002 --requests 300 --concurrency 20 \
  --out reports/load_v2_slow_0.json

# MOCK_SLOW_RATE=0.03 (mặc định)
MOCK_SLOW_RATE=0.03 AGENT_VERSION=v2 PORT=8002 python app.py
python load_test.py --url http://localhost:8002 --requests 300 --concurrency 20 \
  --out reports/load_v2_slow_0.03.json

# MOCK_SLOW_RATE=0.1
MOCK_SLOW_RATE=0.1 AGENT_VERSION=v2 PORT=8002 python app.py
python load_test.py --url http://localhost:8002 --requests 300 --concurrency 20 \
  --out reports/load_v2_slow_0.1.json
```

**Câu hỏi:** Vì sao avg tăng nhẹ mà p99 tăng vọt? → Tail latency: chỉ ~3–10% request chậm, kéo p99 lên mạnh nhưng ít ảnh hưởng trung bình. **SLO nên đặt theo p95/p99**, không theo average.

> `load_test.py` trả exit code 1 khi vi phạm SLO nhưng **vẫn lưu file** với `--out`.

### 7.4. Exercise 7.3 — Eval & quality gate

```bash
python eval/run_eval.py --url http://localhost:8001 --out reports/eval_v1.json
python eval/run_eval.py --url http://localhost:8002 --out reports/eval_v2.json \
       --baseline reports/eval_v1.json
```

**Nhiệm vụ 1:** v2 sai 2 câu (`scaling-03`, `security-02`). Đọc `missing_keywords` trong `reports/eval_v2.json`, thêm tài liệu vào `KNOWLEDGE_BASE` (file `utils/mock_llm.py`) để đạt 100% mà **không regression**:

```python
# utils/mock_llm.py — thêm vào cuối KNOWLEDGE_BASE
(["hpa", "kubernetes", "autoscal"],
 "Kubernetes HPA (Horizontal Pod Autoscaler) scale số pod dựa trên CPU, memory "
 "hoặc custom metrics như RPS hay độ dài hàng đợi."),
(["jwt"],
 "API key là chuỗi bí mật cố định, không tự hết hạn. JWT là token có chữ ký số, chứa "
 "thông tin user và thời điểm hết hạn; server xác minh chữ ký mà không cần tra database."),
```

> ⚠️ Sửa `KNOWLEDGE_BASE` rồi phải **tắt và bật lại agent v2** (app không tự nạp lại code). Chạy eval cuối:

```bash
python eval/run_eval.py --url http://localhost:8002 --min-accuracy 1.0 \
  --baseline reports/eval_v2.json --out reports/eval_v2_fixed.json
```

Phải in `Quality gate ... ✅ PASS` và sinh `reports/eval_v2_fixed.json`.

**Nhiệm vụ 2:** viết 1 job CI (GitHub Actions) fail nếu accuracy < 85%. Ví dụ `.github/workflows/eval.yml`:

```yaml
name: quality-gate
on: [pull_request]
jobs:
  eval:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.11" }
      - name: Run agent + eval
        working-directory: 06-lab-complete/benchmark-observability/develop
        run: |
          pip install -r requirements.txt
          AGENT_VERSION=v2 MOCK_ERROR_RATE=0 python app.py &
          sleep 3
          python eval/run_eval.py --url http://localhost:8000 --min-accuracy 0.85
```

`run_eval.py` trả exit code 1 khi không đạt → job fail → chặn merge.

> **Sản phẩm CP7:** trong `develop/reports/`: `load_v2_c1.json`, `load_v2_c10.json`, `load_v2_c50.json`, `load_v2_c100.json`, ba file `load_v2_slow_*.json`, `eval_v1.json`, `eval_v2.json`, `eval_v2_fixed.json`. `BENCHMARK_REPORT.md` bắt đầu điền (mục 1, 2, 3).

### ✅ Checklist CP7

- [x] Đã thêm metric **`agent_question_length_chars`** (Histogram) và giải thích vì sao không dùng label cho độ dài.
- [x] Có đủ 4 file load test **`load_v2_c1.json`, `load_v2_c10.json`, `load_v2_c50.json`, `load_v2_c100.json`**.
- [x] Có đủ 3 file so sánh `MOCK_SLOW_RATE`: **`load_v2_slow_0.json`, `load_v2_slow_0.03.json`, `load_v2_slow_0.1.json`**.
- [x] Có **`eval_v1.json`** và **`eval_v2.json`** (v2 = 91.3%, 21/23).
- [x] Đã sửa `KNOWLEDGE_BASE`, **tắt/bật lại v2**, chạy eval cuối → **`eval_v2_fixed.json`** và `Quality gate ... ✅ PASS` (23/23, không regression).
- [x] Có job CI (`.github/workflows/quality-gate.yml`) dùng exit code của `run_eval.py` để chặn merge (accuracy < 85%).
- [x] Điền `BENCHMARK_REPORT.md` mục **1 (SLO)**, **2 (hiệu năng)**, **3 (chất lượng)** bằng số thật (đã copy JSON ra `reports/` gốc repo).

---

## CP8 — Part 7 Bước 2: Observability stack + nộp bài

Thời lượng: làm sau giờ lab, trước deadline. Chạy trong `06-lab-complete/benchmark-observability/production/`.

> ⚠️ **Khác Exercise 7.4:** bật stack **ngay từ đầu** bằng lệnh có `-p k5-day14-observability` để tránh trùng project với các thư mục `production` khác. Mọi lệnh `docker compose` (kể cả `logs`, `down`) dùng cùng `-p`.

### 8.1. Bật stack

```bash
cd 06-lab-complete/benchmark-observability/production
cp .env.example .env
docker compose -p k5-day14-observability up -d --build --scale agent=1
docker compose -p k5-day14-observability ps
```

| Service | URL | Ghi chú |
|---|---|---|
| Agent (qua Nginx) | http://localhost:8080 | Header `X-API-Key: day14-lab-key` |
| Grafana | http://localhost:3000 | Dashboard "Day 14 — AI Agent Overview" (admin/admin) |
| Prometheus | http://localhost:9090 | *Status → Target health*, *Alerts* |
| Jaeger | http://localhost:16686 | Service `observable-agent` |
| Locust | http://localhost:8089 | Web UI tạo tải |

Kiểm tra nhanh:

```bash
curl -s -i -X POST http://localhost:8080/ask \
  -H "X-API-Key: day14-lab-key" -H "Content-Type: application/json" \
  -d '{"question": "Trong distributed tracing, span là gì?"}'
curl -i http://localhost:8080/metrics   # → 404: /metrics bị nginx chặn từ ngoài
```

### 8.2. Exercise 7.4 — Tạo tải & đọc dashboard

- **Web UI:** mở http://localhost:8089 → Number of users `30`, Ramp up `5` → Start.
- **Headless (có CSV để nộp):**

```bash
docker compose -p k5-day14-observability run --rm locust \
  -f /mnt/locust/locustfile.py --host http://nginx \
  --headless -u 30 -r 5 -t 2m --csv /mnt/results/v2_2replicas
```

Trả lời (ghi vào `BENCHMARK_REPORT.md`):

1. p95 và avg là bao nhiêu? Khoảng cách đó = tail latency.
2. Panel "Requests/s theo instance": Nginx có chia đều traffic không?
3. Vì sao input tokens/s > output tokens/s? (prompt có context + system prompt dài hơn câu trả lời.)
4. `curl http://localhost:8080/metrics` trả về gì? → 404, vì nginx chặn `/metrics` để không lộ ra ngoài.

### 8.3. Exercise 7.5 — Tracing trong Jaeger

1. Jaeger → Service `observable-agent` → Find Traces → sort **Longest First**.
2. Mở trace chậm nhất: span `chat mock-llm-small` thường chiếm nhiều thời gian nhất.
3. Tìm trace lỗi: thêm Tags `error=true`, xem event `exception`.
4. Lấy `trace_id` từ log rồi tìm lại trong Jaeger:

```bash
docker compose -p k5-day14-observability logs agent | grep llm_error | head -1
```

Chụp `screenshots/jaeger-slow-trace.png` và `jaeger-error-trace.png`.

### 8.4. Exercise 7.6 — Alerts

Unit test alert rules:

```bash
docker run --rm -v "$PWD/prometheus:/p" --entrypoint promtool \
  prom/prometheus:v3.16.0 test rules /p/alert_rules_test.yml
```

Làm **ít nhất 2** thí nghiệm (mục 2.6 README), đổi `.env` rồi `docker compose -p k5-day14-observability up -d` để áp dụng; giữ Locust chạy ~30 user:

| # | Thay đổi | Alert mong đợi |
|---|---|---|
| A | `MOCK_ERROR_RATE=0.2` | `AgentHighErrorRate` sau ~1 phút |
| B | `MOCK_SLOW_RATE=0.3` | `AgentHighLatencyP95` sau ~2 phút |
| C | `LLM_MODEL=mock-llm-large` | `LLMCostBurnRateHigh` |
| D | `docker pause production-agent-1` | `AgentInstanceDown` (dùng `docker pause`, không `docker stop`) |
| E | `AGENT_VERSION=v1` | Không có alert (lỗi **chất lượng** không làm metric hạ tầng đỏ — chỉ eval bắt được) |

Ghi lại **thời gian từ lúc đổi đến lúc alert firing**. Chụp `screenshots/prometheus-alert-firing.png` thấy ≥2 alert cùng firing.

### 8.5. Exercise 7.7 + Benchmark scaling

Benchmark scale (Locust headless, 100 user, 2 phút):

```bash
# 1 instance
docker compose -p k5-day14-observability up -d --scale agent=1
docker compose -p k5-day14-observability run --rm locust \
  -f /mnt/locust/locustfile.py --host http://nginx \
  --headless -u 100 -r 10 -t 2m --csv /mnt/results/scale_1

# 3 instance
docker compose -p k5-day14-observability up -d --scale agent=3
docker compose -p k5-day14-observability run --rm locust \
  -f /mnt/locust/locustfile.py --host http://nginx \
  --headless -u 100 -r 10 -t 2m --csv /mnt/results/scale_3
```

> Locust web UI **không** tự ghi CSV → phải chạy headless. Chờ ~15 giây sau khi scale để Prometheus (DNS SD) và Nginx thấy instance mới.

Chụp `screenshots/grafana-dashboard.png` (có tải), ghi số liệu scale vào `BENCHMARK_REPORT.md`, rồi dọn stack:

```bash
docker compose -p k5-day14-observability down -v
```

> Chép log + chụp ảnh **trước** khi `down`.

### 8.6. Đóng gói để nộp

```bash
# từ gốc repo
mkdir -p reports benchmark-results
cp -r 06-lab-complete/benchmark-observability/develop/reports/. reports/
cp -r 06-lab-complete/benchmark-observability/production/benchmark-results/. benchmark-results/
```

### 8.7. Câu hỏi thảo luận (ghi vào báo cáo)

- E không firing alert → lỗi chất lượng phát hiện bằng **eval** (golden dataset) và **synthetic/quality check**, không bằng metric hạ tầng.
- Prometheus dùng mô hình **pull** vì dễ kiểm soát target, phát hiện target down (`up == 0`); Cloud Run scale-về-0 thì pull không phù hợp → cần push gateway/synthetic check.
- Label `user_id` với 100.000 user → 100.000 time series → Prometheus hết RAM (cardinality bùng nổ).
- Trace mọi request tốn kém → **sampling** (giữ 10%) đánh đổi giữa chi phí lưu trữ và khả năng debug.
- `for: 1m` là để tránh alert fatigue; `for: 0s` báo giả liên tục, `for: 30m` phát hiện sự cố quá trễ.

### ✅ Checklist CP8

- [x] Stack chạy với **cùng `-p k5-day14-observability`** cho mọi lệnh (`up`, `logs`, `run`, `down`).
- [x] `promtool test rules /p/alert_rules_test.yml` → **PASS** (SUCCESS).
- [x] Đã chạy Locust tạo tải (~30 user) và thấy dashboard Grafana nhảy số.
- [x] Ảnh **`grafana-dashboard.png`** (đang có tải, thấy Golden Signals: 11.3 req/s, err 0.81%, p95 296ms).
- [x] Ảnh **`jaeger-slow-trace.png`** (span chậm nhất + số ms) và **`jaeger-error-trace.png`** (có event `exception`).
- [x] Ít nhất **2 thí nghiệm** "phá hệ thống" + ghi **thời gian từ lúc đổi → alert firing** (A ~1m38s, B ~2m27s, D ~45s).
- [x] Ảnh **`prometheus-alert-firing.png`** thấy **≥2 alert cùng firing** (AgentHighErrorRate + AgentHighLatencyP95).
- [x] Benchmark scale: có **`benchmark-results/scale_1_stats.csv`** và **`scale_3_stats.csv`** (Locust headless).
- [x] Điền `BENCHMARK_REPORT.md` mục **4 (observability + chaos + trace)**, **5 (scaling)**, **6 (kết luận)**.
- [x] Đã copy JSON/CSV ra `reports/` và `benchmark-results/` ở gốc repo.
- [x] Đã dọn stack: `docker compose -p k5-day14-observability down -v`.

> Ghi chú môi trường: cổng 3000 đã bị app khác chiếm nên Grafana được map **3001→3000** bằng `docker-compose.override.yml` tạm thời (đã xoá sau khi xong); production `Dockerfile` được thêm `ENV PYTHONUSERBASE=/home/agent/.local` để user non-root thấy package.

---

## Checklist nộp bài & lỗi thường gặp

### Tự kiểm tra trước khi nộp (theo SUBMISSION.md)

- [x] Tên repo đúng mẫu (`K5-L3B-DAY14-NgoNgocHai-2A202603939-Deployment-Benchmark-Observability`). ⏳ **CÒN LẠI: xác nhận repo Public**.
- [ ] Trong `06-lab-complete/`: `python check_production_ready.py` báo **`PASS 12/12`** (đầy đủ, có Docker, chạy trong WSL2). — Hiện **11/12 (40/40 checks)** trên Windows; ⚠️ Graceful shutdown cần WSL2.
- [x] `MISSION_ANSWERS.md` trả lời đủ Part 1–5, có dán output script chấm (Part 6) và mục **AI log**.
- [x] `DEPLOYMENT.md` có URL chạy được (`/health` 200, `/ready` 200, `/ask` không key 401, có key 200).
- [x] `BENCHMARK_REPORT.md` điền đủ mục 1–6; `reports/` (10 JSON), `benchmark-results/` (2 CSV) và 7 ảnh trong `screenshots/` có mặt.
- [x] Số trong `BENCHMARK_REPORT.md` khớp file JSON/CSV (đã đối chiếu).
- [x] Không có `.env`/secret trong repo và lịch sử commit: `git log --all --oneline -- '*.env' '.env'` không in gì.
- [x] Không có email, số điện thoại trong bài.

### Lỗi hay gặp & cách xử lý

| Lỗi | Nguyên nhân | Cách sửa |
|---|---|---|
| `422 Unprocessable Entity` ở Part 1/2 | Bản develop nhận `question` **query param** | `curl -X POST "http://localhost:8000/ask?question=Hello"` |
| `docker compose up` báo thiếu file | Part 2/5 cần `.env.local` | `touch .env.local` trong `02-docker/production/` và `05-scaling-reliability/production/` |
| Build image sai đường dẫn | Part 2 build từ **gốc repo** | `docker build -f 02-docker/develop/Dockerfile -t my-agent:develop .` |
| Compose nhầm app bài khác | Ba thư mục tên `production` trùng project | Dùng `-p k5-day14-scaling` / `-p k5-day14-observability` cho **tất cả** lệnh của bài đó |
| Token Part 4 sai | CODE_LAB ghi `/token`, `admin/secret` | Dùng `POST /auth/token` với `student/demo123` |
| Part 5 gọi sai | CODE_LAB ghi cổng 80, `/ask` | Dùng cổng **8080**, endpoint **`POST /chat`** |
| Graceful shutdown luôn ⚠️ | Chạy Python Windows | Chạy trong WSL2 (`python -c "import os; print(os.name)"` → `posix`) |
| Eval không đổi kết quả sau khi sửa KB | Agent không tự nạp lại code | Tắt rồi bật lại agent v2 |
| Locust không có CSV | Dùng web UI | Chạy **headless** với `--csv` |
| Port 8000 đã bị chiếm | Server cũ còn chạy | `Ctrl+C` hoặc `lsof -ti:8000 | xargs kill -9` (Linux/WSL) |

### Luật cần nhớ (RULES.md)

- **Được dùng AI** nhưng phải ghi vào mục **AI log** trong `MISSION_ANSWERS.md`; **không bịa số đo**.
- **Không được sửa**: `06-lab-complete/check_production_ready.py` và `golden_dataset.jsonl`. Sửa `check_production_ready.py` → Part 6 = **0 điểm**.
- **Không commit** `.env`, `AGENT_API_KEY` thật, token deploy. Lỡ commit → đổi key mới ngay + báo Lab Coach (**−10 điểm** nếu có secret trong lịch sử commit).
- Xong lab thì tắt stack Docker (`docker compose down -v` kèm đúng `-p`), xoá service cloud sau khi được chấm.

> **Chúc bạn hoàn thành PASS 12/12 và có URL public chạy được!**
