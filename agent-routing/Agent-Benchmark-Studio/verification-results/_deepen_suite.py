"""Add answer-free distractor documents so retrieval depth matters.

The first draft of the suite hit a ceiling: with 2-3 documents per case, one `search` or
`verify` exposed nearly the whole corpus, so a competent reader scored 20/20 under both
policies and the suite could not separate them. Real corpora are not like that.

This pass gives every case a deeper pile of distractors that reuse the question's own
vocabulary — so they outrank the authoritative document on word overlap — while
containing no accepted answer. Retrieval depth then decides whether the authoritative
document is ever seen, which is precisely what the two routing policies disagree about.

A guard at the end asserts that no distractor contains any accepted answer for its case.
"""
import json
import re
import unicodedata
import urllib.error
import urllib.request

from _build_suite import CASES  # noqa: E402

STUDIO = "http://127.0.0.1:8767"
FILLERS_PER_CASE = 9


def normalize(text):
    return " ".join(re.findall(r"\w+", unicodedata.normalize("NFKC", text).casefold()))


TEMPLATES = [
    "Hướng dẫn nội bộ nhắc rằng {kw} phải được ghi nhận theo đúng biểu mẫu hiện hành, "
    "không ghi tay ngoài biểu mẫu.",
    "Mọi thay đổi liên quan tới {kw} đều phải trình người phụ trách trước khi áp dụng, "
    "kèm lý do thay đổi.",
    "Phần phụ lục giải thích các thuật ngữ dùng khi mô tả {kw}, nhưng không nêu bất kỳ số "
    "liệu cụ thể nào.",
    "Biên bản họp giao ban có nhắc tới {kw} trong phần thảo luận chung, và chuyển nội dung "
    "chi tiết sang kỳ sau.",
    "Danh mục tài liệu liệt kê các văn bản có đề cập {kw}, kèm ký hiệu lưu trữ của từng văn bản.",
    "Ghi chú kỹ thuật lưu ý rằng số liệu về {kw} đã được chuyển sang bảng tổng hợp riêng và "
    "không còn giữ trong phần mô tả.",
    "Tổ kiểm tra đề nghị rà soát lại cách trình bày thông tin {kw} để tránh hiểu sai giữa "
    "các kỳ báo cáo.",
    "Bản thuyết minh nêu nguyên tắc chung khi xử lý {kw}, và dẫn chiếu sang quy chuẩn áp dụng.",
    "Thư trao đổi nội bộ xác nhận đã nhận được yêu cầu về {kw} và đang chờ bộ phận chuyên "
    "môn trả lời.",
    "Phần mở đầu của báo cáo mô tả bối cảnh chung của {kw} mà không đưa ra con số nào.",
    "Nhật ký vận hành ghi nhận có kiểm tra hạng mục {kw} trong kỳ, kết quả không có bất thường.",
    "Phiếu đề xuất kiến nghị bổ sung nội dung về {kw} vào tài liệu tập huấn cho nhân sự mới.",
]


def keywords(question):
    stop = {"bao", "nhieu", "nhiêu", "la", "là", "gi", "gì", "cua", "của", "co", "có",
            "duoc", "được", "mot", "một", "trong", "cho", "va", "và", "ai", "nao", "nào",
            "hien", "hiện", "thanh", "thành", "tai", "tại", "den", "đến", "sau", "khi",
            "phai", "phải", "theo", "cac", "các", "hai", "tren", "trên", "giua", "giữa"}
    words = [w for w in re.findall(r"\w+", question) if len(w) > 2 and w.casefold() not in stop]
    return words


def fillers(case):
    words = keywords(case["question"])
    out = []
    for i in range(FILLERS_PER_CASE):
        # Reuse a run of the question's own words so the filler outranks the gold document.
        span = words[i % max(1, len(words) - 2): i % max(1, len(words) - 2) + 4] or words
        kw = " ".join(span)
        text = TEMPLATES[i % len(TEMPLATES)].format(kw=kw)
        out.append({"id": f"{case['id']}-phu-{i + 1}", "text": text, "primary": False})
    return out


suite = []
for case in CASES:
    docs = [{k: v for k, v in d.items()} for d in case["documents"]]
    for d in docs:
        d.setdefault("primary", False)
    extra = fillers(case)
    # Guard: no distractor may contain an accepted answer.
    for d in extra:
        norm = normalize(d["text"])
        for answer in case["answers"]:
            assert normalize(answer) not in norm, (case["id"], d["id"], answer)
    docs.extend(extra)
    assert len(docs) <= 30, case["id"]
    assert all(len(d["text"]) <= 2800 for d in docs), case["id"]
    suite.append({"id": case["id"], "question": case["question"],
                  "answers": case["answers"], "documents": docs})

json.dump(suite, open("verification-results/benchmark-suite-20-deep.json", "w", encoding="utf-8"),
          indent=2, ensure_ascii=False)

req = urllib.request.Request(
    STUDIO + "/api/template", json.dumps({"cases": suite}, ensure_ascii=False).encode(),
    {"Content-Type": "application/json", "Origin": STUDIO})
try:
    with urllib.request.urlopen(req, timeout=60) as r:
        template = json.load(r)
except urllib.error.HTTPError as e:
    print("SUITE REJECTED:", json.load(e)["error"])
    raise SystemExit(1)

json.dump(template, open("verification-results/benchmark-suite-20-deep-template.json", "w",
                         encoding="utf-8"), indent=2, ensure_ascii=False)
print("cases:", len(suite))
print("docs per case:", sorted({len(c["documents"]) for c in suite}))
print("max doc chars:", max(len(d["text"]) for c in suite for d in c["documents"]))
print("distractor answer-leak guard: passed")
print("suite_sha256:", template["suite_sha256"])
