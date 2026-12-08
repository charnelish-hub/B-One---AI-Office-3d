#!/usr/bin/env python3
"""B One Corp — Hub Server.

Penghubung antar divisi: Office 3D Training (index.html) <-> Marketing Studio 3D.
Hanya memakai pustaka bawaan Python (tanpa pip). Jalankan:

    python3 hub/hub_server.py            # http://127.0.0.1:8780

Endpoint (JSON, CORS terbuka):
    GET  /api/hub/ping
    GET  /api/hub/state                      semua tugas lintas divisi
    POST /api/hub/task    {from,to,desc,links[],files[{name,size}]}
    GET  /api/hub/inbox?division=training    tugas masuk yang belum selesai untuk divisi itu
    POST /api/hub/update  {id,status,by,note}  status: accepted|in_progress|done
    GET  /api/hub/events?after=<n>           log kejadian (polling)
Halaman Training juga disajikan di "/" supaya satu alamat cukup.
"""
import json, os, threading, time
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parent.parent
DATA = Path(os.environ.get("HUB_DATA", Path(__file__).resolve().parent / "hub-data.json"))
HOST = os.environ.get("HUB_HOST", "127.0.0.1")
PORT = int(os.environ.get("HUB_PORT", "8780"))
DIVISIONS = {"training", "marketing"}
STATUSES = {"queued", "accepted", "in_progress", "done"}
LOCK = threading.Lock()
STATE = {"seq": 0, "tasks": [], "events": []}


def load():
    try:
        d = json.loads(DATA.read_text(encoding="utf-8"))
        STATE.update({k: d[k] for k in ("seq", "tasks", "events") if k in d})
    except Exception:
        pass


def save():
    try:
        DATA.write_text(json.dumps(STATE, ensure_ascii=False, indent=1), encoding="utf-8")
    except Exception:
        pass


def event(kind, task, text):
    STATE["seq"] += 1
    STATE["events"].append({"n": STATE["seq"], "t": int(time.time() * 1000), "kind": kind, "task": task["id"], "text": text})
    del STATE["events"][:-300]


def clean(s, n):
    return str(s or "").strip()[:n]


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *a):
        pass

    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Private-Network", "true")

    def _json(self, data, status=200):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self._cors()
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(204)
        self._cors()
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_GET(self):
        u = urlparse(self.path)
        q = parse_qs(u.query)
        if u.path == "/api/hub/ping":
            return self._json({"ok": True, "name": "B One Corp Hub", "divisions": sorted(DIVISIONS), "time": int(time.time() * 1000)})
        if u.path == "/api/hub/state":
            with LOCK:
                return self._json({"tasks": STATE["tasks"], "seq": STATE["seq"]})
        if u.path == "/api/hub/inbox":
            div = (q.get("division") or [""])[0]
            if div not in DIVISIONS:
                return self._json({"error": "division tidak dikenal"}, 400)
            with LOCK:
                inbox = [t for t in STATE["tasks"] if t["to"] == div and t["status"] != "done"]
                outbox = [t for t in STATE["tasks"] if t["from"] == div]
            return self._json({"inbox": inbox, "outbox": outbox, "seq": STATE["seq"]})
        if u.path == "/api/hub/events":
            after = int((q.get("after") or ["0"])[0] or 0)
            with LOCK:
                return self._json({"events": [e for e in STATE["events"] if e["n"] > after], "seq": STATE["seq"]})
        return self._static(u.path)

    def do_POST(self):
        u = urlparse(self.path)
        try:
            n = int(self.headers.get("Content-Length") or 0)
            body = json.loads(self.rfile.read(n) or b"{}") if n <= 200_000 else None
            if body is None:
                return self._json({"error": "terlalu besar"}, 413)
        except Exception:
            return self._json({"error": "JSON tidak valid"}, 400)
        if u.path == "/api/hub/task":
            frm, to, desc = clean(body.get("from"), 20), clean(body.get("to"), 20), clean(body.get("desc"), 600)
            if frm not in DIVISIONS or to not in DIVISIONS or frm == to or not desc:
                return self._json({"error": "from/to harus training|marketing (berbeda) dan desc wajib"}, 400)
            links = [clean(x, 500) for x in (body.get("links") or []) if str(x).startswith(("http://", "https://"))][:20]
            files = [{"name": clean(f.get("name"), 200), "size": int(f.get("size") or 0)} for f in (body.get("files") or []) if isinstance(f, dict)][:20]
            with LOCK:
                tid = "hub%d" % (len(STATE["tasks"]) + 1)
                t = {"id": tid, "from": frm, "to": to, "desc": desc, "links": links, "files": files, "status": "queued",
                     "created": int(time.time() * 1000), "updated": int(time.time() * 1000), "by": "", "note": ""}
                STATE["tasks"].append(t)
                event("task", t, f"{frm} → {to}: {desc}")
                save()
            return self._json({"ok": True, "task": t})
        if u.path == "/api/hub/update":
            tid, status = clean(body.get("id"), 40), clean(body.get("status"), 20)
            if status not in STATUSES:
                return self._json({"error": "status tidak valid"}, 400)
            with LOCK:
                t = next((x for x in STATE["tasks"] if x["id"] == tid), None)
                if not t:
                    return self._json({"error": "tugas tidak ditemukan"}, 404)
                t["status"], t["updated"] = status, int(time.time() * 1000)
                if body.get("by"):
                    t["by"] = clean(body.get("by"), 80)
                if body.get("note"):
                    t["note"] = clean(body.get("note"), 600)
                event("status", t, f"{t['to']}: {t['desc']} → {status}" + (f" ({t['by']})" if t["by"] else ""))
                save()
            return self._json({"ok": True, "task": t})
        return self._json({"error": "tidak ada"}, 404)

    def _static(self, path):
        rel = "index.html" if path in ("/", "") else path.lstrip("/")
        target = (ROOT / rel).resolve()
        if target != (ROOT / "index.html").resolve():  # hanya halaman Training yang disajikan
            self.send_error(HTTPStatus.NOT_FOUND)
            return
        body = target.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(body)


def main():
    load()
    srv = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"B One Corp Hub berjalan di http://{HOST}:{PORT}  (Training: /, API: /api/hub/*)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()


if __name__ == "__main__":
    main()
