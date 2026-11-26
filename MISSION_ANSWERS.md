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
| 1 | | |
| 2 | | |
| 3 | | |
| 4 | | |
| 5 | | |
| 6 | | |
| 7 | | |

- Anti-pattern mà bản production đã sửa (kèm dòng code):
  >

### Exercise 1.2: Kết quả gọi bản develop

```text
# dán output curl -X POST "http://localhost:8000/ask?question=Hello"
```

### Exercise 1.3: Comparison table

| Feature | Develop | Production | Why Important? |
|---|---|---|---|
| Config | | | |
| Health check | | | |
| Logging | | | |
| Shutdown | | | |
| Binding | | | |
| Port | | | |
| Debug/reload | | | |

---

## Part 2: Docker

### Exercise 2.1: Dockerfile questions

1. Base image:
2. Working directory:
3. Tại sao `COPY requirements.txt` trước `COPY . .`:
4. CMD vs ENTRYPOINT:

### Exercise 2.2: Kết quả chạy container (develop)

```text
# dán output curl (query param)
```

### Exercise 2.3: Image size comparison

```text
- Develop    (my-agent:develop)  : ___ MB
- Production (my-agent:advanced) : ___ MB
- Chênh lệch = (X - Y) / X * 100 : ___ %
```

### Exercise 2.4: Stack 2.4

- Sơ đồ các service:
- Kết quả test qua nginx:

```text
# dán output curl /health và /ask qua nginx
```

---

## Part 3: Cloud Deployment

### Exercise 3.1/3.2: Deploy agent Part 6

- Platform:
- URL public:
- Ảnh: `screenshots/dashboard.png`, `screenshots/running.png`, `screenshots/test.png`

```text
# dán 4 mã HTTP: /health /ready /ask(no key) /ask(with key) → 200 200 401 200
```

### So sánh `railway.toml` vs `render.yaml`

>

### Exercise 3.3: Pipeline Cloud Run (3–5 dòng)

>

---

## Part 4: API Security

### Exercise 4.1: Kết quả 401 / 200 (bản develop)

```text
# dán output curl -i 401 (thiếu key) và 200 (đúng key)
```

### Exercise 4.2: JWT flow (lấy token)

```text
# dán output POST /auth/token (che token)
```

### Exercise 4.3: Rate limiting + kết quả 429

```text
# dán output vòng lặp curl thấy 429 (che token)
```

- Algorithm:
- Limit (`student`):
- Cách bypass cho admin:

### Exercise 4.4: Cost guard — cách làm

>

---

## Part 5: Scaling & Reliability

### Exercise 5.1–5.3

- Liveness (`/health`) vs Readiness (`/ready`):
- Graceful shutdown:
- Stateless (vì sao state phải ở Redis):

### Exercise 5.4: Load balancing — kết quả

```text
# dán các dòng X-Served-By khác nhau
```

### Exercise 5.5: `test_stateless.py`

```text
# dán output
```

---

## Part 6: Final Project — output `check_production_ready.py`

> Dán phần `📋 Checklist Deliverable` của output, kết quả cuối phải là `🎉 PASS 12/12`.

```text

```

---

## AI log

> Ghi mỗi lần dùng AI cho code Part 6 hoặc cho câu trả lời: hỏi gì, nhận gì, tự sửa và tự kiểm tra thế nào.

| # | Hỏi gì | AI trả gì | Tự sửa / tự kiểm tra |
|---|---|---|---|
| 1 | | | |
