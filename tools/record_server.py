"""Local recording site.

    python3 tools/record_server.py

Then open http://localhost:8765 in Chrome or Safari. Recordings are saved into
recordings/ as <folder>-<track>.<ext>. A re-recorded clip moves the old take to
recordings/_old/ instead of deleting it. Only your own computer can reach the site.
"""

import json
import re
import shutil
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
import recording_script  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SITE = Path(__file__).resolve().parent / "record_site"
RECORDINGS = ROOT / "recordings"
OLD = RECORDINGS / "_old"
PORT = 8765
MAX_BYTES = 30 * 1024 * 1024

AUDIO_TYPES = {"webm": "audio/webm", "ogg": "audio/ogg", "mp4": "audio/mp4", "wav": "audio/wav"}
ID_RE = re.compile(r"^\d\d-\d{3}$")
ALLOWED_HOSTS = {f"localhost:{PORT}", f"127.0.0.1:{PORT}"}
ALLOWED_ORIGINS = {f"http://localhost:{PORT}", f"http://127.0.0.1:{PORT}"}

CLIPS = recording_script.build()
CLIP_IDS = {c["id"] for c in CLIPS}


def saved_files():
    """id -> file info for every clip that has a recording."""
    found = {}
    for f in RECORDINGS.glob("*-*.*"):
        stem, ext = f.stem, f.suffix.lstrip(".")
        if f.is_file() and stem in CLIP_IDS and ext in AUDIO_TYPES:
            st = f.stat()
            found[stem] = {"file": f.name, "size": st.st_size, "mtime": int(st.st_mtime)}
    return found


class Handler(BaseHTTPRequestHandler):
    server_version = "Recorder/1"

    def log_message(self, fmt, *args):
        pass  # quiet

    def _ok_host(self):
        return self.headers.get("Host", "") in ALLOWED_HOSTS

    def _send(self, code, body=b"", ctype="text/plain; charset=utf-8", extra=None):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def _json(self, obj, code=200):
        self._send(code, json.dumps(obj).encode(), "application/json")

    def do_GET(self):
        if not self._ok_host():
            return self._send(403, b"forbidden")
        path = urlparse(self.path).path
        if path == "/":
            return self._send(200, (SITE / "index.html").read_bytes(), "text/html; charset=utf-8")
        if path == "/api/script":
            return self._json({"clips": CLIPS, "notes": recording_script.SECTION_NOTES})
        if path == "/api/status":
            return self._json(saved_files())
        if path.startswith("/recordings/"):
            name = path[len("/recordings/"):]
            f = RECORDINGS / name
            if "/" in name or not f.is_file() or f.suffix.lstrip(".") not in AUDIO_TYPES:
                return self._send(404, b"not found")
            return self._send(200, f.read_bytes(), AUDIO_TYPES[f.suffix.lstrip(".")])
        self._send(404, b"not found")

    def do_POST(self):
        if not self._ok_host():
            return self._send(403, b"forbidden")
        origin = self.headers.get("Origin")
        if (origin and origin not in ALLOWED_ORIGINS) or self.headers.get("X-Recorder") != "1":
            return self._send(403, b"forbidden")
        url = urlparse(self.path)
        if url.path != "/api/save":
            return self._send(404, b"not found")
        q = parse_qs(url.query)
        clip_id = (q.get("id") or [""])[0]
        ext = (q.get("ext") or [""])[0]
        if not ID_RE.match(clip_id) or clip_id not in CLIP_IDS or ext not in AUDIO_TYPES:
            return self._json({"error": "bad id or format"}, 400)
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0 or length > MAX_BYTES:
            return self._json({"error": "bad size"}, 400)
        data = self.rfile.read(length)

        RECORDINGS.mkdir(exist_ok=True)
        for old in RECORDINGS.glob(f"{clip_id}.*"):
            if old.is_file():
                OLD.mkdir(exist_ok=True)
                shutil.move(str(old), str(OLD / f"{old.stem}-{int(time.time())}{old.suffix}"))
        target = RECORDINGS / f"{clip_id}.{ext}"
        tmp = RECORDINGS / f".{clip_id}.part"
        tmp.write_bytes(data)
        tmp.replace(target)
        self._json({"ok": True, **saved_files()[clip_id]})


def main():
    RECORDINGS.mkdir(exist_ok=True)
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    print(f"Recording site running: http://localhost:{PORT}")
    print(f"Saving to {RECORDINGS}")
    print("Press Ctrl-C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
