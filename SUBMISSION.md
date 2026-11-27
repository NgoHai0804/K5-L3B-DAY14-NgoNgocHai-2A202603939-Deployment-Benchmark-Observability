# Cách nộp bài — Day 14 (cá nhân)

> Mỗi học viên nộp **một** repo, **một** link trên LMS.
> Điểm: [RUBRIC.md](RUBRIC.md) · Luật: [RULES.md](RULES.md) · Lịch làm: [CHECKPOINTS.md](CHECKPOINTS.md).
> Nội dung từng file nộp (mẫu `MISSION_ANSWERS.md`, `DEPLOYMENT.md`, `BENCHMARK_REPORT.md`): [DAY14_DELIVERY_CHECKLIST.md](DAY14_DELIVERY_CHECKLIST.md).

## Tên repository

```text
K5-<L3A hoặc L3B>-DAY14-HoVaTen-MSSV-Deployment-Benchmark-Observability
```

Ví dụ: `K5-L3A-DAY14-NguyenVanA-2A2026xxxxx-Deployment-Benchmark-Observability`.
Họ tên viết liền, không dấu, viết hoa chữ cái đầu. Repo để **Public** để Lab Coach mở được.

### Tạo repo

1. Fork repo này về tài khoản GitHub cá nhân.
2. Vào **Settings → Repository name**, đổi tên theo mẫu trên.
3. Clone bản fork về máy và làm bài **trong bản fork**, không làm trên repo đề bài.

Làm Part 6 ngay trong `06-lab-complete/` của bản fork, không copy code ra thư mục khác: Lab Coach chạy `check_production_ready.py` và eval tại đúng các đường dẫn này. Cây thư mục `app/` ở gốc repo trong `DAY14_DELIVERY_CHECKLIST.md` mục 2 không áp dụng cho lớp K5.

## Cấu trúc phải nộp

```text
K5-L3A-DAY14-HoVaTen-MSSV-Deployment-Benchmark-Observability/
├── MISSION_ANSWERS.md          # Part 1–5 + output check_production_ready.py + AI log
├── DEPLOYMENT.md               # URL public, lệnh test, biến môi trường đã đặt
├── BENCHMARK_REPORT.md         # Part 7, copy từ BENCHMARK_REPORT_TEMPLATE.md rồi điền
├── reports/                    # Part 7 — JSON của load test và eval
│   ├── load_v2_c1.json … load_v2_c100.json
│   ├── load_v2_slow_0.json, load_v2_slow_0.03.json, load_v2_slow_0.1.json   # so sánh MOCK_SLOW_RATE
│   ├── eval_v1.json
│   ├── eval_v2.json
│   └── eval_v2_fixed.json
├── benchmark-results/          # Part 7 — CSV của Locust
│   ├── scale_1_stats.csv
│   └── scale_3_stats.csv
├── screenshots/
│   ├── dashboard.png  running.png  test.png             # Part 3 / 6 — deploy
│   └── grafana-dashboard.png  jaeger-slow-trace.png
│       jaeger-error-trace.png  prometheus-alert-firing.png   # Part 7
└── 06-lab-complete/            # Part 6 — code đã sửa hết TODO, PASS 12/12
```

`load_test.py`, `run_eval.py` (khi có `--out`) và Locust ghi file ở thư mục chạy lệnh. `BENCHMARK_REPORT.md` đã tạo ở đầu CP7, không copy lại template. Trước khi nộp, từ gốc repo copy JSON và CSV ra:

```bash
mkdir -p reports benchmark-results
cp -r 06-lab-complete/benchmark-observability/develop/reports/. reports/
cp -r 06-lab-complete/benchmark-observability/production/benchmark-results/. benchmark-results/
```

## Deadline

- **23h59 (GMT+7) ngày lab.** Lab Coach có thể thông báo deadline khác; thông báo của Lab Coach được ưu tiên.
- Nộp **link repo** trên LMS. Không nộp file zip. Commit cuối trước deadline là bản được chấm (xem [RULES.md](RULES.md)).

## Tự kiểm tra trước khi nộp

- [x] Tên repo đúng mẫu: tên hiện tại `K5-L3B-DAY14-NgoNgocHai-2A202603939-Deployment-Benchmark-Observability` (đúng `K5-<L3B>-DAY14-HoVaTen-MSSV-...`). ⏳ **CÒN LẠI: xác nhận repo Public** (mở link ở cửa sổ ẩn danh không 404).
- [ ] Trong `06-lab-complete/`: `python check_production_ready.py` báo `PASS 12/12` (bản đầy đủ, có Docker). — Hiện **11/12 (40/40 checks)** trên Windows; ⚠️ `Graceful shutdown` chỉ đạt khi chạy **trong WSL2** (`os.name == posix`).
- [x] `MISSION_ANSWERS.md` trả lời đủ Part 1–5, có dán output script chấm (mục Part 6) và mục AI log.
- [x] `DEPLOYMENT.md` có URL chạy được: `/health` 200, `/ready` 200, `/ask` không key 401, có key 200 (URL Render: https://k5-day14-agent-w71z.onrender.com).
- [x] `BENCHMARK_REPORT.md` điền đủ mục 1–6; `reports/` (10 JSON), `benchmark-results/` (2 CSV) và **7 ảnh** trong `screenshots/` có mặt.
- [x] Số trong `BENCHMARK_REPORT.md` khớp file JSON/CSV (đã đối chiếu eval accuracy 4.35%/91.3%/100%, load p95/p99, scale_1/scale_3).
- [x] Không có `.env` hay secret trong repo và lịch sử commit (`git log --all --oneline -- '*.env' '.env'` không in gì; `.env.local` đã được gitignore; không có `sk-...`/`password123` trong `06-lab-complete`).
- [x] Không có email, số điện thoại trong bài (đã quét `.md/.json/.txt/.csv` — không có).
