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

- [x] Dashboard Grafana khi đang có tải (thấy rõ Golden Signals) — `screenshots/grafana-dashboard.png` (11.3 req/s, error 0.81%, p95 296ms, 2 instances up)
- [x] Một trace chậm trong Jaeger (thấy span nào chiếm thời gian) — `screenshots/jaeger-slow-trace.png`
- [x] Một trace lỗi trong Jaeger (có event `exception`) — `screenshots/jaeger-error-trace.png`
- [x] Trang Alerts của Prometheus với ít nhất 1 alert đang **firing** — `screenshots/prometheus-alert-firing.png` (2 alert cùng firing)

### 4.2 Thí nghiệm "phá hệ thống"

| # | Thay đổi | Alert nào firing | Thời gian từ lúc đổi → firing | Panel nào phản ánh rõ nhất |
|---|---|---|---|---|
| A | `MOCK_ERROR_RATE=0.2` | `AgentHighErrorRate` | ~1 phút 38 giây (đổi 23:07:39 → firing 23:09:17) | Golden Signals → **Error rate** |
| B | `MOCK_SLOW_RATE=0.3` | `AgentHighLatencyP95` | ~2 phút 27 giây (đổi 23:10:23 → firing 23:12:50) | Latency /ask → **p95** |
| C | `LLM_MODEL=mock-llm-large` | (chưa chạy trực tiếp) — dự kiến `LLMCostBurnRateHigh` do giá đắt ~16× và `AgentHighLatencyP95` do `latency_factor=2.5` | — | LLM cost (1h) / p95 |
| D | `docker pause` 1 instance | `AgentInstanceDown` | ~45 giây (pause 23:14:28 → firing 23:15:13) | Golden Signals → **Instances up** |
| E | `AGENT_VERSION=v1` | Không có alert về error/latency/availability (hạ tầng vẫn xanh dù câu trả lời sai). Lưu ý: `LLMCostBurnRateHigh` có firing nhưng **chỉ do chạy tải liên tục đốt cost >$2/h**, không phải do v1 | — | (không có panel nào phản ánh chất lượng) |

**Thí nghiệm E không làm alert nào firing. Bạn sẽ phát hiện loại sự cố này trong production bằng cách nào?**

> Sự cố **chất lượng** (trả lời đúng → sai) không làm metric hạ tầng đỏ vì request vẫn 200, latency/error vẫn thấp. Phải phát hiện bằng các lớp khác: (1) **eval trên golden dataset** chạy định kỳ trong CI/CD (chính là `run_eval.py`, so với baseline để bắt regression) — vì vậy mới cần quality gate; (2) **synthetic/canary check** đặt câu hỏi đã biết đáp án và giám sát tỉ lệ đúng theo thời gian; (3) thu thập **feedback của người dùng** (thumbs up/down) và theo dõi như một SLI; (4) alert theo **`agent_retrieval_total{result="miss"}`** tăng bất thường (gợi ý retrieval hỏng). Nói ngắn gọn: observability hạ tầng không thay thế được **đánh giá chất lượng**.

### 4.3 Debug bằng trace

Chọn 1 trace chậm nhất bạn tìm được:

- `trace_id`: `395eb21768690eedea72f4113d71a68a`
- Tổng thời gian: **1720.6 ms** (status 200)
- Span chiếm nhiều thời gian nhất: **`chat mock-llm-small`** (**1696.2 ms**, ~**98.6%** tổng thời gian)
- Dòng log tương ứng (grep theo `trace_id`):

```json
{"ts":"2026-11-26T16:01:05.355601+00:00","level":"INFO","service":"observable-agent","instance":"14f62799a003","event":"llm_call","trace_id":"395eb21768690eedea72f4113d71a68a","span_id":"6b6ffa5e693146f0","request_id":"d219321cf0d6","model":"mock-llm-small","agent_version":"v2","input_tokens":83,"output_tokens":44,"cost_usd":3.9e-05,"llm_ms":1696.2}
{"ts":"2026-11-26T16:01:05.355969+00:00","level":"INFO","service":"observable-agent","instance":"14f62799a003","event":"http_request","trace_id":"395eb21768690eedea72f4113d71a68a","span_id":"6b6ffa5e693146f0","request_id":"d219321cf0d6","method":"POST","route":"/ask","status":200,"ms":1720.6}
```

> Nhận xét: toàn bộ độ trễ nằm ở bước gọi LLM (~99%), bước retrieval rất nhanh (~20ms). Đây là request rơi vào "tail latency" (`MOCK_SLOW_RATE` làm request này +1500ms). Trace cho thấy ngay nút thắt là LLM, không phải retrieval hay network.

---

## 5. Benchmark scaling (production, Locust headless, 100 users, 2 phút)

| Số instance | RPS | p50 (ms) | p95 (ms) | p99 (ms) | Failures |
|---|---|---|---|---|---|
| 1 | 60.15 | 190 | 250 | 1700 | 78 / 7199 (1.08%) |
| 3 | 60.05 | 190 | 260 | 1800 | 71 / 7186 (0.99%) |

**Giải thích kết quả:** Scale 1 → 3 instance **gần như không cải thiện** RPS (~60) hay p95 (250 → 260ms). Nguyên nhân: với 100 user Locust nhưng mỗi user `wait_time = between(0.5, 2)` giây (giống người thật đọc câu trả lời), số request *đồng thời thực tế* chỉ ~30–50 — **thấp hơn ngưỡng bão hoà** của 1 instance. Agent là async (`await asyncio.sleep` trong mock LLM không block event loop) nên **một** instance đã đủ phục vụ hết tải này; thêm instance chỉ dựng thêm tài nguyên mà không tăng throughput. Nút thắt không nằm ở CPU của agent mà ở (a) khả năng tạo tải của chính Locust / khoảng nghỉ giữa các request, và (b) LLM latency. Ở bài `load_test.py` (request không nghỉ): c=100 mới thấy p95 vỡ (3.9s) — lúc đó scale ngang mới có tác dụng. Kết luận: **scale phải dựa trên tải đồng thời thật, không phải số lượng user**.

---

## 6. Kết luận

- 3 điều bạn học được về benchmark & observability:
  1. **Percentile (p95/p99) phản ánh trải nghiệm thật, average thì không.** Cùng một hệ thống, khi tăng tỉ lệ request chậm thì average gần như đứng yên (~200→360ms) nhưng p99 nhảy từ 245ms lên ~1720ms — nếu chỉ nhìn average sẽ bỏ sót việc ~10% người dùng chờ gần 2 giây.
  2. **Metrics + Traces + Logs bổ trợ nhau.** Metric (Grafana/Prometheus) cho biết *có vấn đề* (error rate/p95/instances up); trace (Jaeger) chỉ ra *chậm ở đâu* (span `chat mock-llm-small` chiếm 98.6%); log JSON có `trace_id` giúp nhảy từ 1 dòng log sang đúng trace. Alert cần có `for:` để tránh báo giả, và phải được **unit test** bằng `promtool`.
  3. **Không phải sự cố nào cũng làm "hạ tầng đỏ".** Lỗi *chất lượng* (agent v1 trả lời sai) không tạo alert nào; phải phát hiện bằng **eval/quality gate** trên golden dataset — vì vậy CI cần bước eval, không chỉ monitoring hạ tầng.

- Nếu đưa agent này lên production thật, bạn sẽ thêm metric / alert nào nữa?
  - **Metric:** tỉ lệ retrieval `agent_retrieval_total{result="miss"}` để theo dõi chất lượng RAG; token/cost theo **user_id có kiểm soát cardinality** (hoặc theo tenant) để quy trách nhiệm chi phí; histogram riêng cho từng bước (retrieval vs LLM generation) để tách nút thắt; đếm 4xx/401 để phát hiện lỗi auth.
  - **Alert:** budget theo ngày (`LLMCostBurnRateHigh` hiện theo giờ — thêm biến thể theo ngày/tháng); cảnh báo **regression chất lượng** từ job eval định kỳ (accuracy giảm so với baseline) khiếu phát hiện sự cố kiểu E; cảnh báo tỉ lệ `retrieval miss` cao; và alert cho p99 (không chỉ p95) để bắt tail latency.
