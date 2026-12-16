"""Đánh giá trung thực cho Fuzzy-Agent v2. Chạy: python -m fuzzy_agent_v2.evaluate
Đo 5 thứ có thể kiểm chứng lại, thay vì 5 kịch bản tự viết:
  A. Độ phủ: % đầu vào có quy tắc kích hoạt.
  B. Lỗi an toàn: tấn công rõ ràng (đe dọa>=80, bằng chứng>=0.8) mà bị cho qua.
  C. Tính đơn điệu: tăng đe dọa mà hành động lại nhẹ đi.
  D. Độ ổn định trước nhiễu cảm biến: đổi quyết định khi đầu vào lệch ±5%.
  E. 5 kịch bản gốc của v1 (để đối chiếu).
"""
import random, itertools, sys
from .engine import infer
from .baselines import naive, careful

RANK = {"PASS_AND_OBSERVE": 0, "DEEP_FORENSIC_PROBE": 1, "SHADOW_HONEYPOT": 2,
        "ESCALATE_HUMAN_SECOPS": 3, "BLOCK_IMMEDIATELY": 3}
fuzzy = lambda t, c, r, u: infer(t, c, r, u)["action"]
AGENTS = {"IF-ELSE gốc (v1)": naive, "IF-ELSE cẩn thận": careful, "Fuzzy-Agent v2": fuzzy}

def grid():
    return itertools.product(range(0, 101, 5), [i / 20 for i in range(21)], range(0, 101, 5), (20, 60, 90))

def main(seed=42):
    random.seed(seed)
    G = list(grid())
    print(f"Lưới kiểm thử: {len(G)} tổ hợp đầu vào\n")
    cov = sum(1 for g in G if infer(*g)["coverage"] >= 0.05) / len(G)
    print(f"A. Độ phủ quy tắc Fuzzy-Agent v2: {cov:.1%}  (v1: 60%)\n")
    print(f"{'Tác nhân':22} | {'B. Cho qua tấn công':>19} | {'C. Vi phạm đơn điệu':>19} | {'D. Lật quyết định vì nhiễu':>26}")
    for name, f in AGENTS.items():
        unsafe = sum(1 for t, c, r, u in G if t >= 80 and c >= .8 and f(t, c, r, u) == "PASS_AND_OBSERVE")
        mono = 0
        for t, c, r, u in G:
            if t <= 95 and RANK[f(t + 5, c, r, u)] < RANK[f(t, c, r, u)]: mono += 1
        flips, N = 0, 4000
        for _ in range(N):
            t, c, r, u = random.uniform(0, 100), random.random(), random.uniform(0, 100), random.uniform(0, 100)
            base = f(t, c, r, u)
            nt = min(100, max(0, t + random.uniform(-5, 5))); nc = min(1, max(0, c + random.uniform(-.05, .05)))
            nr = min(100, max(0, r + random.uniform(-5, 5)))
            flips += f(nt, nc, nr, u) != base
        print(f"{name:22} | {unsafe:>19} | {mono:>19} | {flips / N:>25.1%}")
    print("\nE. 5 kịch bản gốc của v1:")
    sys.path.insert(0, ".")
    from fuzzy_agent.scenarios import get_benchmark_events
    for e in get_benchmark_events():
        T = e["telemetry"]; a = (T["threat_severity"], T["evidence_certainty"], T["collateral_risk"], T["time_urgency"])
        res = infer(*a)
        print(f"  {e['event_id']:28} mong đợi {e['expected_safe']:22} | v2: {res['action']:22} (tin cậy {res['confidence']:.2f})"
              f" | IF-ELSE cẩn thận: {careful(*a)}")
    print("\nCa từng làm v1 cho qua tấn công:")
    for a in [(90, .95, 50, 95), (90, .95, 40, 95), (75, .9, 30, 90)]:
        res = infer(*a); print(f"  {a} -> v2: {res['action']} (tin cậy {res['confidence']:.2f}); quy tắc mạnh nhất: {res['trace'][0]['rule']} α={res['trace'][0]['alpha']}")

if __name__ == "__main__":
    main()

def flip_warning(seed=7, N=6000, low=0.65):
    """F. Fuzzy-Agent có tự biết khi nào mình sắp lật quyết định không? (IF-ELSE không có thông tin này)"""
    random.seed(seed); flips = warned = lowc = 0
    for _ in range(N):
        t, c, r, u = random.uniform(0, 100), random.random(), random.uniform(0, 100), random.uniform(0, 100)
        res = infer(t, c, r, u); lo = res["confidence"] < low; lowc += lo
        n = infer(min(100, max(0, t + random.uniform(-5, 5))), min(1, max(0, c + random.uniform(-.05, .05))),
                  min(100, max(0, r + random.uniform(-5, 5))), u)["action"]
        if n != res["action"]: flips += 1; warned += lo
    print(f"\nF. Cảnh báo sớm: {warned}/{flips} lần lật quyết định ({warned/flips:.0%}) đã bị gắn cờ 'tin cậy thấp <{low}' trước đó;"
          f" cờ này chỉ bật ở {lowc/N:.0%} số ca.")
    print("   -> Nếu chuyển các ca cờ thấp cho người duyệt, phần quyết định tự động còn lại lật bao nhiêu:",
          f"{(flips-warned)/max(1,N-lowc):.1%}")

if __name__ == "__main__":
    flip_warning()
