"""Tune how deep the authoritative document sits, so the suite has a difficulty gradient.

Two earlier drafts failed as measuring instruments:
  * 2-3 documents per case  -> ceiling: a competent reader scored 20/20 under both policies
  * 9 distractors per case  -> floor on the buried cases: both policies missed the same 7

Neither can separate the policies. A useful suite needs cases in the boundary zone, where
reaching the authoritative document depends on how the tool budget gets spent.

`DocumentSession` ranks documents by word overlap with the question, reveals 1 document per
`search` and 2 per `verify`, and the budget is 5 units. The rank of the authoritative
document is therefore the difficulty dial. This script sets that rank per case to a planned
spread from 1 to 9: low ranks should fall to both policies, high ranks to neither, and the
middle band is where a real difference would show.

Distractors restate the question itself, so they reliably outrank the authoritative
document on word overlap while carrying no accepted answer. A guard asserts that.

Writes benchmark-suite-20-tuned.json. No project file is touched.
"""
import json
import re
import unicodedata
import urllib.error
import urllib.request
from collections import Counter

from _build_suite import CASES

STUDIO = "http://127.0.0.1:8767"

# Planned rank of the authoritative document, one per case, in suite order.
TARGET_RANKS = [1, 2, 2, 3, 3, 3, 4, 4, 4, 5, 5, 5, 6, 6, 6, 7, 7, 8, 8, 9]

FRAMES = [
    "Phiếu chuyển yêu cầu ghi nội dung: {q} Yêu cầu đã chuyển cho bộ phận chuyên môn, "
    "nội dung trả lời sẽ bổ sung ở kỳ sau.",
    "Mục lục tra cứu có dòng: {q} Chi tiết xem bảng tổng hợp riêng, không in trong bản này.",
    "Biên bản giao ban nêu câu hỏi: {q} Phần thảo luận được ghi chung và chưa kết luận.",
    "Ghi chú biên tập: {q} Câu này cần rà soát lại cách diễn đạt trước khi đưa vào tài liệu.",
    "Danh mục câu hỏi thường gặp liệt kê: {q} Phần trả lời đang chờ người phụ trách phê duyệt.",
    "Phiếu đề xuất tập huấn đề nghị bổ sung nội dung: {q} vào chương trình cho nhân sự mới.",
    "Thư trao đổi nội bộ xác nhận đã nhận câu hỏi: {q} và đang chờ bộ phận chuyên môn trả lời.",
    "Phụ lục thuật ngữ giải thích các từ dùng trong câu: {q} nhưng không nêu số liệu nào.",
    "Nhật ký tiếp nhận ghi: {q} Người tiếp nhận đã chuyển phiếu sang bước xử lý tiếp theo.",
    "Bản rà soát tài liệu đánh dấu câu: {q} là nội dung cần dẫn chiếu sang quy chuẩn áp dụng.",
    "Phiếu theo dõi tiến độ ghi câu hỏi: {q} Trạng thái hiện tại là đang xử lý.",
    "Biểu mẫu tiếp nhận lưu câu: {q} kèm ký hiệu lưu trữ của phiếu gốc.",
]


def normalize(text):
    return " ".join(re.findall(r"\w+", unicodedata.normalize("NFKC", text).casefold()))


def words(text):
    return re.findall(r"\w+", text.casefold())


def overlap(question, text):
    return sum((Counter(words(question)) & Counter(words(text))).values())


suite, diagnostics = [], []
for case, target in zip(CASES, TARGET_RANKS):
    question = case["question"]
    stem = question.rstrip("?").strip() + "."
    base = [dict(d) for d in case["documents"]]
    for d in base:
        d.setdefault("primary", False)
    gold = next(d for d in base if d["primary"])
    gold_overlap = overlap(question, gold["text"])

    usable = []
    for i, frame in enumerate(FRAMES):
        text = frame.format(q=stem)
        norm = normalize(text)
        if any(normalize(a) in norm for a in case["answers"]):
            continue
        if overlap(question, text) <= gold_overlap:
            continue
        usable.append({"id": f"{case['id']}-phu-{i + 1}", "text": text, "primary": False})

    above = sum(1 for d in base if d is not gold and overlap(question, d["text"]) > gold_overlap)
    need = max(0, target - 1 - above)
    if need > len(usable):
        raise SystemExit(f"{case['id']}: need {need} distractors, only {len(usable)} usable")
    docs = base + usable[:need]
    if len(docs) > 30 or any(len(d["text"]) > 2800 for d in docs):
        raise SystemExit(f"{case['id']}: document limits exceeded")

    ranked = sorted((-overlap(question, d["text"]), d["id"]) for d in docs
                    if overlap(question, d["text"]))
    hit = [i for i, (_, did) in enumerate(ranked, 1) if did == gold["id"]]
    diagnostics.append({"case": case["id"], "target_rank": target,
                        "achieved_rank": hit[0] if hit else None,
                        "documents": len(docs), "retrievable": len(ranked)})
    suite.append({"id": case["id"], "question": question, "answers": case["answers"],
                  "documents": docs})

json.dump(suite, open("verification-results/benchmark-suite-20-tuned.json", "w",
                      encoding="utf-8"), indent=2, ensure_ascii=False)

req = urllib.request.Request(
    STUDIO + "/api/template", json.dumps({"cases": suite}, ensure_ascii=False).encode(),
    {"Content-Type": "application/json", "Origin": STUDIO})
try:
    with urllib.request.urlopen(req, timeout=60) as r:
        template = json.load(r)
except urllib.error.HTTPError as e:
    print("SUITE REJECTED:", json.load(e)["error"])
    raise SystemExit(1)
json.dump(template, open("verification-results/benchmark-suite-20-tuned-template.json", "w",
                         encoding="utf-8"), indent=2, ensure_ascii=False)
json.dump(diagnostics, open("verification-results/suite-difficulty-profile.json", "w",
                            encoding="utf-8"), indent=2, ensure_ascii=False)

print(f"{'case':22s} {'target':>6s} {'achieved':>8s} {'docs':>5s} {'retrievable':>11s}")
for d in diagnostics:
    print(f"{d['case']:22s} {d['target_rank']:6d} {str(d['achieved_rank']):>8s} "
          f"{d['documents']:5d} {d['retrievable']:11d}")
print("\ncases:", len(suite), "| answer-leak guard: passed | suite_sha256:",
      template["suite_sha256"])
