"""Loopback mock of an OpenAI-compatible /chat/completions endpoint.

Used only to exercise the studio's live-measurement plumbing without any real provider,
real model or real API key. Case A returns usage; case B omits usage entirely; case C
returns a malformed body, so the studio's missing-data and error paths are both tested.
"""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import sys

SEEN_AUTH = []


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        body = json.loads(self.rfile.read(length))
        SEEN_AUTH.append(self.headers.get("Authorization"))
        question = json.loads(body["messages"][1]["content"])
        docs = question["documents"]
        q = question["question"]

        if "capital" in q.lower():
            answer, quote, usage = "Paris", docs[0]["text"][:40], {"total_tokens": 120}
        elif "river" in q.lower():
            answer, quote, usage = "Seine", docs[0]["text"][:40], None  # no usage block
        else:
            self.send_response(200)
            payload = b'{"choices": [{"message": {"content": "not json"}}]}'
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
            return

        content = json.dumps({"answer": answer,
                              "evidence": [{"id": docs[0]["id"], "quote": quote}]})
        out = {"choices": [{"message": {"content": content}}]}
        if usage:
            out["usage"] = usage
        payload = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)


if __name__ == "__main__":
    port = int(sys.argv[1])
    with ThreadingHTTPServer(("127.0.0.1", port), Handler) as srv:
        print(f"mock endpoint on http://127.0.0.1:{port}", flush=True)
        srv.serve_forever()
