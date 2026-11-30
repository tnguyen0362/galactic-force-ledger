"""studio_inject_server: serves mirror files to Roblox Studio for injection.

The Assistant plugin's execute_luau can HttpGet localhost in plugin security
context, so heavy payload data (terrain chunks, script sources) never passes
through the agent's context — Studio fetches it directly.

Endpoints:
  /file?path=<repo-relative>   raw bytes of a repo file (path traversal guarded)
  /health                      200 ok
"""
import http.server, os, sys, urllib.parse

ROOT = os.path.dirname(os.path.abspath(os.path.dirname(__file__)))

class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        if u.path == "/health":
            self.send_response(200); self.end_headers(); self.wfile.write(b"ok"); return
        if u.path == "/file":
            q = urllib.parse.parse_qs(u.query)
            rel = (q.get("path") or [""])[0]
            full = os.path.normpath(os.path.join(ROOT, rel))
            if not full.startswith(ROOT) or not os.path.isfile(full):
                self.send_response(404); self.end_headers(); return
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            with open(full, "rb") as f:
                self.wfile.write(f.read())
            return
        self.send_response(404); self.end_headers()

    def log_message(self, *a):
        pass

if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8471
    http.server.ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
