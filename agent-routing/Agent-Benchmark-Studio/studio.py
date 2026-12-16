"""Loopback dashboard for paired document-agent evaluation."""
from argparse import ArgumentParser
from hashlib import sha256
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Lock
from time import perf_counter
import json
import re
import unicodedata

from state_routing import StateRouter, run
from state_routing.cli import ChatReader
from state_routing.demo import Fixture, Rules
from state_routing.documents import Document, DocumentSession
from state_routing.pilot import train

PAGE = Path(__file__).with_name("index.html")
JOB = Lock()
MAX_BODY = 2_000_000


def normalize(text):
    return " ".join(re.findall(r"\w+", unicodedata.normalize("NFKC", text).casefold()))


def nonnegative(value):
    return type(value) in (int, float) and 0 <= value < float("inf")


def canonical_cases(raw):
    if not isinstance(raw, list) or not 1 <= len(raw) <= 50:
        raise ValueError("Upload 1 to 50 benchmark cases.")
    cases = []
    ids = set()
    for case in raw:
        if not isinstance(case, dict):
            raise ValueError("Each case must be a JSON object.")
        ident, question = case.get("id"), case.get("question")
        answers, docs = case.get("answers"), case.get("documents")
        if not isinstance(ident, str) or not ident or ident in ids:
            raise ValueError("Case IDs must be nonempty and unique.")
        if not isinstance(question, str) or not question.strip():
            raise ValueError("Each case needs a question.")
        if not isinstance(answers, list) or not answers or any(
            not isinstance(x, str) or not normalize(x) for x in answers
        ):
            raise ValueError("Each case needs nonempty accepted answers.")
        if not isinstance(docs, list) or not 1 <= len(docs) <= 30:
            raise ValueError("Each case needs 1 to 30 text passages.")
        doc_ids = set()
        parsed = []
        for doc in docs:
            if not isinstance(doc, dict):
                raise ValueError("Each document must be an object.")
            did, text = doc.get("id"), doc.get("text")
            if (not isinstance(did, str) or not did or did in doc_ids
                    or not isinstance(text, str) or not text.strip() or len(text) > 2800
                    or type(doc.get("primary", False)) is not bool):
                raise ValueError("Use unique document IDs and text of 1 to 2800 characters.")
            doc_ids.add(did)
            parsed.append({"id": did, "text": text, "primary": doc.get("primary", False)})
        cases.append({"id": ident, "question": question, "answers": answers, "documents": parsed})
        ids.add(ident)
    return cases


def fingerprint(cases):
    data = json.dumps(cases, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return sha256(data.encode()).hexdigest()


def grade(case, answer, quotes, **metrics):
    documents = {doc["id"]: doc["text"] for doc in case["documents"]}
    valid = {key: quote for key, quote in quotes.items()
             if isinstance(quote, str) and len(quote.strip()) >= 8 and key in documents
             and quote in documents[key]}
    correct = normalize(answer) in {normalize(value) for value in case["answers"]}
    return {"id": case["id"], "answer": answer, "correct": correct, "quotes": valid,
            "has_verbatim_quote": bool(valid), **metrics}


def summarize(rows):
    n = len(rows)
    correct = sum(row["correct"] for row in rows)
    result = {
        "cases": n, "correct": correct, "accuracy": correct / n,
        "correct_with_quote": sum(row["correct"] and row["has_verbatim_quote"] for row in rows),
    }
    for key in ("tokens", "seconds", "tool_units", "model_calls"):
        known = [row[key] for row in rows if row.get(key) is not None]
        result[key + "_coverage"] = len(known)
        result["mean_" + key] = sum(known) / n if len(known) == n else None
        if key in ("tokens", "tool_units"):
            result[key + "_per_correct"] = sum(known) / correct if len(known) == n and correct else None
    return result


def package(mode, rows, digest=None):
    return {"mode": mode, "suite_sha256": digest, "rows": rows,
            "metrics": {name: summarize(items) for name, items in rows.items()}}


def demo():
    policies = {"Mức 2": StateRouter(*train()), "Luật cố định": Rules()}
    rows = {}
    for name, policy in policies.items():
        rows[name] = []
        for task_id in range(10000, 10400):
            task = Fixture(task_id)
            result = run(task, policy)
            rows[name].append({
                "id": str(task_id), "answer": result.answer.text,
                "correct": result.answer.text == task.task.gold, "has_verbatim_quote": False,
                "tokens": None, "model_calls": None, "seconds": result.elapsed_seconds,
                "tool_units": result.tool_cost,
            })
    return package("simulation", rows)


def external_rows(bundle, cases, digest):
    if not isinstance(bundle, dict) or bundle.get("suite_sha256") != digest:
        raise ValueError("External result must match the SHA-256 of this benchmark suite.")
    supplied = bundle.get("results")
    if not isinstance(supplied, list) or len(supplied) != len(cases):
        raise ValueError("External result must include exactly one row for every case.")
    indexed = {}
    for row in supplied:
        if not isinstance(row, dict) or not isinstance(row.get("id"), str):
            raise ValueError("External result rows need a valid ID.")
        ident = row["id"]
        if ident in indexed or not isinstance(row.get("answer"), str):
            raise ValueError("Duplicate external ID or missing answer.")
        if not isinstance(row.get("quotes", {}), dict):
            raise ValueError("External quotes must be an object keyed by document ID.")
        for key in ("tokens", "seconds", "model_calls"):
            value = row.get(key)
            if value is not None and not nonnegative(value):
                raise ValueError(f"Invalid external metric: {key}.")
        indexed[ident] = row
    if set(indexed) != {case["id"] for case in cases}:
        raise ValueError("External IDs must match the benchmark case IDs.")
    return [
        grade(case, indexed[case["id"]]["answer"], indexed[case["id"]].get("quotes", {}),
              tokens=indexed[case["id"]].get("tokens"), seconds=indexed[case["id"]].get("seconds"),
              model_calls=indexed[case["id"]].get("model_calls"))
        for case in cases
    ]


def compare(data, reader_type=ChatReader):
    cases = canonical_cases(data.get("cases"))
    digest = fingerprint(cases)
    imported = data.get("external")
    external = external_rows(imported, cases, digest) if imported is not None else None
    base, model = data.get("base_url"), data.get("model")
    if not isinstance(base, str) or not isinstance(model, str) or not model.strip():
        raise ValueError("Set an API base URL and a model name.")
    if len(cases) > 20:
        raise ValueError("Run at most 20 cases at once in the live comparison.")
    key = data.get("api_key")
    if key is not None and not isinstance(key, str):
        raise ValueError("API key must be text.")
    calls, budget = data.get("max_calls", 3), data.get("budget", 5)
    if type(calls) is not int or not 1 <= calls <= 6 or type(budget) is not int or not 0 <= budget <= 5:
        raise ValueError("Use 1–6 model calls and 0–5 tool units per case.")
    policies = {"Mức 2": StateRouter(*train()), "Luật cố định": Rules()}
    rows = {name: [] for name in policies}
    for position, case in enumerate(cases):
        order = list(policies)
        if position % 2:
            order.reverse()
        for name in order:
            docs = [Document(**doc) for doc in case["documents"]]
            reader = reader_type(base, model, calls, 180, key or None)
            started = perf_counter()
            result = run(DocumentSession(case["question"], docs, reader), policies[name], budget=budget)
            elapsed = perf_counter() - started
            rows[name].append(grade(
                case, result.answer.text, reader.quotes, tokens=result.total_tokens,
                model_calls=reader.calls, seconds=elapsed, tool_units=result.tool_cost,
                errors=reader.errors,
            ))
    if external is not None:
        rows["Agent đối chiếu (nhập kết quả)"] = external
    return package("live", rows, digest)


class Handler(BaseHTTPRequestHandler):
    def response(self, status, payload, content_type="application/json"):
        body = payload if isinstance(payload, bytes) else json.dumps(
            payload, ensure_ascii=False, allow_nan=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", content_type + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/":
            self.response(200, PAGE.read_bytes(), "text/html")
        else:
            self.response(404, {"error": "Not found."})

    def do_POST(self):
        if self.path not in ("/api/demo", "/api/template", "/api/compare"):
            self.response(404, {"error": "Not found."})
            return
        if self.headers.get("Origin") != f"http://127.0.0.1:{self.server.server_port}":
            self.response(403, {"error": "Open this interface on its local URL."})
            return
        if not JOB.acquire(blocking=False):
            self.response(409, {"error": "A benchmark is already running."})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= MAX_BODY or self.headers.get_content_type() != "application/json":
                raise ValueError("Provide a JSON body below 2 MB.")
            data = json.loads(self.rfile.read(length))
            if not isinstance(data, dict):
                raise ValueError("Expected a JSON object.")
            if self.path == "/api/demo":
                result = demo()
            elif self.path == "/api/template":
                cases = canonical_cases(data.get("cases"))
                result = {"suite_sha256": fingerprint(cases), "results": [
                    {"id": case["id"], "answer": "", "quotes": {},
                     "tokens": None, "seconds": None, "model_calls": None} for case in cases
                ]}
            else:
                result = compare(data)
            self.response(200, result)
        except (ValueError, TypeError, KeyError) as exc:
            self.response(400, {"error": str(exc)})
        finally:
            JOB.release()


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8767)
    args = parser.parse_args()
    with ThreadingHTTPServer(("127.0.0.1", args.port), Handler) as server:
        print(f"Agent Benchmark Studio: http://127.0.0.1:{args.port}", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()
