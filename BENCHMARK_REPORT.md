# Benchmark & Observability Report — Day 14

> Mọi con số phải lấy từ report JSON / CSV / screenshot thật, không ước lượng.

**Họ tên:** Ngô Ngọc Hải — MSSV 2A202603939
**Ngày chạy:** 2026-11-26
**Môi trường:** Windows 11 + Python 3.12.10, Docker Desktop 29.8.2 (agent develop chạy local, không container)

---

## 1. SLO của agent

| SLI | SLO | Lý do chọn ngưỡng này |
|---|---|---|
| p95 latency `/ask` | < 500 ms | Người dùng chat chấp nhận chờ tối đa ~0.5s cho phản hồi tương tác; 500ms là mức phổ biến cho API đồng bộ. |
| Error rate `/ask` | < 2 % | Cho phép một ít lỗi upstream tạm thời (mock `MOCK_ERROR_RATE=0.01`), nhưng phải đủ thấp để không ảnh hưởng trải nghiệm. |
| Accuracy trên golden dataset | ≥ 85 % | Quality gate trong CI — đủ cao để bắt regression mà không quá khắt khe với eval keyword-based. |

---

## 2. Benchmark hiệu năng (develop, `load_test.py`)

### 2.1 Concurrency vs latency (agent v2)

| Concurrency | RPS | p50 (ms) | p95 (ms) | p99 (ms) | Error rate | SLO |
|---|---|---|---|---|---|---|
| 1 | 3.81 | 206.4 | 239.1 | 1715.2 | 0.67% | ✅ PASS |
| 10 | 38.98 | 191.0 | 225.0 | 1712.8 | 1.00% | ✅ PASS |
| 50 | 109.27 | 204.7 | 279.5 | 1721.2 | 1.00% | ✅ PASS |
| 100 | 49.31 | 387.8 | 3869.4 | 4355.3 | 1.00% | ❌ FAIL |

**Nhận xét:** RPS tăng gần tuyến tính từ c=1 → c=10 → c=50 (3.8 → 39 → 109 req/s) vì agent async, `await asyncio.sleep` không chặn event loop nên phục vụ nhiều request song song. Nhưng đến **c=100 thì RPS tụt còn 49 req/s và p95 vọt lên 3.9s**: đã vượt "knee" — số request đồng thời vượt khả năng xử lý, request bị xếp hàng, tail latency cộng dồn. Kết luận: chỉ scale tới ~50 song song; quá ngưỡng đó cần thêm instance (scale ngang) chứ không tăng concurrency.

### 2.2 Tail latency

| `MOCK_SLOW_RATE` | avg (ms) | p95 (ms) | p99 (ms) |
|---|---|---|---|
| 0 | 197.4 | 238.8 | 245.0 |
| 0.03 (mặc định) | 268.2 | 252.9 | 1726.8 |
| 0.1 | 366.1 | 1700.8 | 1720.1 |

**Nhận xét:** Khi tỉ lệ request chậm tăng, **average tăng rất ít** (197 → 268 → 366ms) nhưng **p99 bùng nổ** (245 → 1727 → 1720ms) và p95 cũng vọt lên khi slow_rate=0.1 (238 → 1701ms). Percentile (p95/p99) nhạy với tail latency hơn hẳn average vì nó bắt đúng nhóm request chậm bất thường, còn average bị "pha loãng" bởi đa số request nhanh. Vì vậy SLO phải đặt theo p95/p99 — nếu chỉ nhìn average sẽ tưởng hệ thống ổn trong khi ~10% người dùng đang chờ gần 2 giây.

### 2.3 Metric bổ sung (Exercise 7.1)

Đã thêm vào `app.py` một Histogram:

```python
QUESTION_LENGTH = Histogram(
    "agent_question_length_chars", "Độ dài câu hỏi (ký tự)",
    buckets=(20, 50, 100, 200, 500, 1000, 2000),
)
# trong endpoint /ask:
QUESTION_LENGTH.observe(len(body.question))
```

Kiểm tra: `curl http://localhost:8002/metrics | grep agent_question_length_chars` → có `_bucket{le=...}`, `_sum`, `_count`.

- **Vì sao dùng Histogram chứ không dùng label cho độ dài?** Độ dài câu hỏi có vô số giá trị; nếu đặt làm label (ví dụ `length="137"`) thì mỗi giá trị tạo một time series mới → cardinality bùng nổ, Prometheus tốn RAM. Histogram gom giá trị vào vài bucket cố định nên số series giới hạn, vẫn tính được percentile bằng `histogram_quantile`.
- **Vì sao middleware dùng `route.path` (route template) thay vì URL thật?** URL thật có thể chứa id/đường dẫn tuỳ ý (bot quét `/wp-admin`, `/.env`, `/a1b2c3...`) → mỗi URL thành một label value riêng → số time series nổ. Dùng route template (`/ask`) gộp mọi request về cùng một series.

---

## 3. Benchmark chất lượng (develop, `eval/run_eval.py`)

| Chỉ số | Agent v1 | Agent v2 | Agent v2 (sau khi sửa KB) |
|---|---|---|---|
| Accuracy | 4.3% (1/23) | 91.3% (21/23) | 100% (23/23) |
| Avg tokens / câu | 56.9 | 109.1 | 114.0 |
| Tổng cost (USD) | 0.000401 | 0.000762 | 0.000794 |
| Cost / câu đúng (USD) | 0.00040095 | 0.00003627 | 0.00003451 |
| Quality gate | ❌ FAIL | ✅ PASS | ✅ PASS (min-accuracy 1.0) |

**Những câu v2 trả lời sai ban đầu và cách bạn sửa:**

| ID | Keyword bị thiếu | Bạn đã sửa gì |
|---|---|---|
| scaling-03 | cpu, memory, custom metrics | Thêm entry `(["hpa","kubernetes","autoscal"], "...HPA... dựa trên CPU, memory hoặc custom metrics...")` vào `KNOWLEDGE_BASE` |
| security-02 | token, hết hạn, chữ ký | Thêm entry `(["jwt","api key"], "API key cố định không tự hết hạn; JWT là token có chữ ký số và thời điểm hết hạn...")` vào `KNOWLEDGE_BASE` |

**Nhận xét về trade-off chất lượng / chi phí / latency giữa v1 và v2:**
v2 (có retrieval RAG) tăng accuracy từ 4.3% → 91.3% (và 100% sau khi sửa KB) nhưng đánh đổi: **avg tokens tăng gần gấp đôi** (57 → 109, vì prompt phải kèm context), kéo theo **tổng cost tăng** ($0.000401 → $0.000762) và latency p95 tăng nhẹ (192 → 239ms do thêm bước retrieval). Tuy nhiên **cost/câu trả lời ĐÚNG lại giảm mạnh** ($0.000401 → $0.0000345, ~11×): trả lời đúng nhiều hơn nên tiền bỏ ra hiệu quả hơn hẳn. Kết luận: với bài toán QA, v2 rõ ràng đáng dùng — chi phí tăng ít nhưng chất lượng tăng vọt; chỉ cần tiếp tục theo dõi `cost_per_correct` như chỉ số quyết định.

---

## 4. Observability stack (production)

### 4.1 Screenshot

- [ ] Dashboard Grafana khi đang có tải (thấy rõ Golden Signals)
- [ ] Một trace chậm trong Jaeger (thấy span nào chiếm thời gian)
- [ ] Một trace lỗi trong Jaeger (có event `exception`)
- [ ] Trang Alerts của Prometheus với ít nhất 1 alert đang **firing**

### 4.2 Thí nghiệm "phá hệ thống"

| # | Thay đổi | Alert nào firing | Thời gian từ lúc đổi → firing | Panel nào phản ánh rõ nhất |
|---|---|---|---|---|
| A | `MOCK_ERROR_RATE=0.2` | | | |
| B | `MOCK_SLOW_RATE=0.3` | | | |
| C | `LLM_MODEL=mock-llm-large` | | | |
| D | `docker pause` 1 instance | | | |
| E | `AGENT_VERSION=v1` | | | |

**Thí nghiệm E không làm alert nào firing. Bạn sẽ phát hiện loại sự cố này trong production bằng cách nào?**

...

### 4.3 Debug bằng trace

Chọn 1 trace chậm nhất bạn tìm được:

- `trace_id`: ...
- Tổng thời gian: ... ms
- Span chiếm nhiều thời gian nhất: ... (... ms, ...%)
- Dòng log tương ứng (grep theo `trace_id`):

```json

```

---

## 5. Benchmark scaling (production, Locust headless, 100 users, 2 phút)

| Số instance | RPS | p50 (ms) | p95 (ms) | p99 (ms) | Failures |
|---|---|---|---|---|---|
| 1 | | | | | |
| 3 | | | | | |

**Giải thích kết quả:** Scale có cải thiện p95 không? Nút thắt nằm ở đâu?

...

---

## 6. Kết luận

- 3 điều bạn học được về benchmark & observability:
  1. ...
  2. ...
  3. ...
- Nếu đưa agent này lên production thật, bạn sẽ thêm metric / alert nào nữa?

...
