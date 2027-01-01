"""End-to-end: installs into a temporary home, answers the wizard in a terminal, talks to a fake service."""
import json, os, pty, select, stat, subprocess, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from jarvis import providers as P, voice as V, widgets as W

KEY = "test-key-not-real"
SEEN = []


class Fake(BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def reply(self, code, obj, **h):
        self.send_response(code)
        for k, v in h.items(): self.send_header(k, v)
        self.end_headers(); self.wfile.write(json.dumps(obj).encode())

    def ok(self): return KEY in (self.headers.get("x-api-key") or self.headers.get("Authorization") or "")

    def do_GET(self):
        if self.path.startswith("/go"): return self.reply(302, {}, Location="/v1/models")
        self.reply(200, {"data": [{"id": "small-model"}, {"id": "big-model"}]}) if self.ok() else self.reply(401, {"error": KEY})

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"]))); SEEN.append((self.path, body))
        if not self.ok(): return self.reply(401, {})
        self.reply(200, {"content": [{"type": "text", "text": "hello A"}]} if self.path.endswith("/messages") else {"choices": [{"message": {"content": "hello O"}}]})


class Kit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.s = ThreadingHTTPServer(("127.0.0.1", 0), Fake); threading.Thread(target=cls.s.serve_forever, daemon=True).start()
        cls.url = f"http://127.0.0.1:{cls.s.server_port}/v1"

    @classmethod
    def tearDownClass(cls): cls.s.shutdown(); cls.s.server_close()

    def cfg(self, provider, key=KEY): return dict(provider=provider, base_url=self.url, api_key=key, model="small-model")

    def test_both_formats(self):
        for p, want in (("anthropic", "hello A"), ("openai", "hello O")):
            self.assertEqual(P.ask(self.cfg(p), [{"role": "user", "content": "hi"}], "s"), want)
            self.assertIn("big-model", P.models(self.cfg(p)))

    def test_errors_hide_key(self):
        with self.assertRaises(P.ProviderError) as e: P.models(self.cfg("openai", "wrong-secret"))
        self.assertIn("401", str(e.exception)); self.assertNotIn("secret", str(e.exception))

    def test_no_redirect_and_no_plain_http(self):
        with self.assertRaises(P.ProviderError): P.models({**self.cfg("openai"), "base_url": self.url.replace("/v1", "/go")})
        for u in ("http://example.com/v1", "ftp://x", "https://a:b@example.com", ""):
            with self.assertRaises(P.ProviderError): P.check_url(u)

    def test_install_and_wizard(self):
        with tempfile.TemporaryDirectory() as h:
            env = {"HOME": h, "PATH": f"{h}/.local/bin:/usr/bin:/bin", "TERM": "dumb", "LANG": "C.UTF-8"}
            (b := Path(h, ".local/bin")).mkdir(parents=True); (b / "jarvis").write_text("someone else's program")
            pid, fd = pty.fork()
            if not pid: os.execve(ROOT / "install.sh", ["install.sh", "--no-screen", "--skills"], env)
            out = ""
            def wait(word):
                nonlocal out
                end = time.time() + 15; start = len(out)
                while word not in out[start:]:
                    self.assertTrue(select.select([fd], [], [], max(0, end - time.time()))[0], out[-500:]); out += os.read(fd, 4096).decode()
            for word, answer in (("assistant", ""), ("call you", "Sam"), ("language", "Turkish"), ("city", ""), ("Number", "9"), ("Number", "6"), ("address", "http://example.com"),
                                 ("Number", "6"), ("address", self.url), ("hidden", "bad"), ("Model name", "x"), ("Number", "6"), ("address", self.url), ("hidden", KEY), ("search", "big"), ("Number", "1"), ("Turn on voice", "n")):
                wait(word); os.write(fd, (answer + "\n").encode())
            wait("Done."); os.waitpid(pid, 0); os.close(fd)
            self.assertNotIn(KEY, out)
            self.assertEqual((b / "jarvis").read_text(), "someone else's program")
            f = Path(h, ".config/jarvis-kit/config.json"); c = json.loads(f.read_text())
            self.assertEqual(stat.S_IMODE(f.stat().st_mode), 0o600); self.assertEqual((c["model"], c["language"]), ("big-model", "Turkish"))
            self.assertIsNone(c["voice"]); self.assertTrue(Path(h, ".claude/skills/jarvis-widget/SKILL.md").exists())
            self.assertTrue(Path(h, ".config/jarvis-kit/widgets/system.py").exists())
            r = subprocess.run([str(b / "jarvis-kit"), "check"], env=env, capture_output=True, text=True, timeout=40)
            self.assertIn("Provider: works", r.stdout, r.stderr); self.assertNotIn(KEY, r.stdout + r.stderr)
            r = subprocess.run(["jarvis-kit", "hi"], env=env, capture_output=True, text=True, timeout=15, executable=str(b / "jarvis-kit"))
            self.assertEqual(r.stdout.strip(), "hello O", r.stderr); self.assertIn("Turkish", SEEN[-1][1]["messages"][0]["content"])


class Widgets(unittest.TestCase):
    def test_widgets(self):
        with tempfile.TemporaryDirectory() as h:
            os.environ["XDG_CONFIG_HOME"] = h; f = W.folder(); f.mkdir(parents=True)
            (f / "a.py").write_text("# title: Trains\n# side: right\n# order: 1\n# share: yes\nimport os\nprint('Next | 10:42'); print('On time'); print(os.environ['JARVIS_CITY'])")
            (f / "b.sh").write_text("#!/bin/sh\n# title: Shell\necho 'x | y | z'"); (f / "b.sh").chmod(0o755)
            (f / "c.py").write_text("raise SystemExit('broken')"); (f / "notes.txt").write_text("not a widget"); (f / "_lib.py").write_text("print(1)")
            board = W.Board({"city": "Ankara"}); cards = board.refresh(); by = {c["title"]: c for c in cards}
            self.assertEqual([c["title"] for c in cards], ["Trains", "Shell", "c"]); self.assertEqual(by["Trains"]["side"], "right")
            self.assertEqual(by["Trains"]["rows"], [{"label": "Next", "value": "10:42"}, {"label": "", "value": "On time"}, {"label": "", "value": "Ankara"}])
            self.assertEqual(by["Shell"]["rows"][0], {"label": "x", "value": "y | z"}); self.assertEqual(by["c"]["rows"][0], {"label": "Error", "value": "broken"})
            self.assertEqual(W.shared(cards), "[Trains]\nNext: 10:42\nOn time\nAnkara"); self.assertEqual(len(W.Board({}).refresh(shared_only=True)), 1)
            (f / "a.py").unlink(); self.assertNotIn("Trains", [c["title"] for c in board.refresh()]); del os.environ["XDG_CONFIG_HOME"]


class Sound(unittest.TestCase):
    def test_record_and_stop(self):
        tone = (b"\x00\x20" * 800 + b"\x00\xe0" * 800) * 10
        with tempfile.NamedTemporaryFile() as f:
            f.write(bytes(16000) + tone + bytes(96000)); f.flush()
            got = V.record(threading.Event(), command=["cat", f.name])
        self.assertTrue(len(tone) < len(got) < len(tone) + 70000, len(got))
        self.assertEqual(V.record(threading.Event(), command=["head", "-c", "320000", "/dev/zero"]), b"")
        stop = threading.Event(); real = V.synthesize; V.synthesize = lambda *a: bytes(48000 * 20)
        try:
            threading.Timer(.3, stop.set).start(); t = time.time(); V.speak({}, "One. Two.", stop, command=["sh", "-c", "exec cat >/dev/null"]); self.assertLess(time.time() - t, 3)
        finally: V.synthesize = real
        self.assertEqual(V.split("Hi there. Second one. Third."), ["Hi there.", "Second one. Third."])


if __name__ == "__main__": unittest.main()
