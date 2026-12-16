"""Exercise the studio's live-comparison API against the loopback mock endpoint.

No real provider, no real model, no real API key. A sentinel string stands in for the
key so the output can be searched for leakage.
"""
import json
import urllib.error
import urllib.request

SENTINEL = "SENTINEL-NOT-A-REAL-KEY-0000"
STUDIO = "http://127.0.0.1:8767"
MOCK = "http://127.0.0.1:8791"

CASES = [
    {"id": "A-capital", "question": "What is the capital of France?",
     "answers": ["Paris"],
     "documents": [
         {"id": "d1", "text": "France is a country in western Europe. Its capital is Paris, "
                              "which sits on the Seine.", "primary": True},
         {"id": "d2", "text": "Paris hosted the Olympic Games. The capital has many museums."},
     ]},
    {"id": "B-river", "question": "Which river flows through the capital?",
     "answers": ["Seine"],
     "documents": [
         {"id": "d1", "text": "The Seine river flows through the capital city of France.",
          "primary": True},
         {"id": "d2", "text": "A river crossing is served by many bridges in the capital."},
     ]},
    {"id": "C-broken", "question": "What is the population figure given?",
     "answers": ["2.1 million"],
     "documents": [
         {"id": "d1", "text": "The population figure given in the report is 2.1 million.",
          "primary": True},
     ]},
]


def post(path, payload):
    req = urllib.request.Request(
        STUDIO + path, json.dumps(payload, ensure_ascii=False).encode(),
        {"Content-Type": "application/json", "Origin": STUDIO})
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.load(r)


# 1. Template for the external agent, keyed to this suite's fingerprint.
template = post("/api/template", {"cases": CASES})
json.dump(template, open("verification-results/external-template.json", "w", encoding="utf-8"),
          indent=2, ensure_ascii=False)
print("suite_sha256:", template["suite_sha256"])

# 2. Fill the template as a stand-in third-party agent: two right, one wrong, quotes verbatim.
filled = {"suite_sha256": template["suite_sha256"], "results": [
    {"id": "A-capital", "answer": "Paris",
     "quotes": {"d1": "Its capital is Paris, which sits on the Seine."},
     "tokens": 300, "seconds": 1.2, "model_calls": 1},
    {"id": "B-river", "answer": "Seine",
     "quotes": {"d1": "The Seine river flows through the capital city of France."},
     "tokens": 280, "seconds": 1.1, "model_calls": 1},
    {"id": "C-broken", "answer": "3 million", "quotes": {},
     "tokens": 260, "seconds": 1.0, "model_calls": 1},
]}
json.dump(filled, open("verification-results/external-filled.json", "w", encoding="utf-8"),
          indent=2, ensure_ascii=False)

# 3. Fingerprint must be enforced: a tampered suite has to be rejected.
tampered = [dict(CASES[0]), CASES[1], CASES[2]]
tampered[0] = {**CASES[0], "question": CASES[0]["question"] + " (edited)"}
try:
    post("/api/compare", {"cases": tampered, "base_url": MOCK, "model": "mock-model",
                          "api_key": SENTINEL, "external": filled,
                          "max_calls": 3, "budget": 5})
    print("FINGERPRINT GUARD: FAILED (tampered suite was accepted)")
except urllib.error.HTTPError as e:
    print("FINGERPRINT GUARD: rejected as expected ->", json.load(e)["error"])

# 4. The real live comparison against the mock endpoint.
result = post("/api/compare", {"cases": CASES, "base_url": MOCK, "model": "mock-model",
                               "api_key": SENTINEL, "external": filled,
                               "max_calls": 3, "budget": 5})
raw = json.dumps(result, ensure_ascii=False)
print("API KEY LEAK CHECK:", "LEAKED" if SENTINEL in raw else "no sentinel in output")
print("authorization-header-only check: key appears in output?",
      SENTINEL in raw)
json.dump(result, open("verification-results/live-path-mock-endpoint.json", "w",
                       encoding="utf-8"), indent=2, ensure_ascii=False)
print(json.dumps(result["metrics"], indent=2, ensure_ascii=False))
