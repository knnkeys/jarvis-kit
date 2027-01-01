"""Checks that print what works and what does not. Never prints a key."""
import shutil
import subprocess
from pathlib import Path

from . import voice, widgets
from .providers import PROVIDERS, ProviderError, ask


def widget(name: str, cfg: dict) -> int:
    file = Path(name).expanduser().resolve()
    if not file.is_file():
        print(f"No such file: {file}")
        return 1
    info, rows = widgets.read(file), widgets.run(file, cfg)
    print(f"[{info['title']}]  side: {info['side']}, every {info['refresh']} seconds, order {info['order']}")
    for r in rows:
        print(f"  {r['label']:<20} {r['value']}" if r["label"] else f"  {r['value']}")
    if not rows:
        print("  (the widget printed nothing)")
    if file.parent != widgets.folder().resolve():
        print(f"Note: widgets are shown only from {widgets.folder()}")
    return 1 if rows and rows[0]["label"] == "Error" else 0


def everything(cfg: dict | None) -> int:
    if not cfg:
        print("Settings: missing. Run setup first.")
        return 1
    bad = 0

    def report(name, test):
        nonlocal bad
        try:
            print(f"{name}: {test()}", flush=True)
        except (ProviderError, OSError, subprocess.SubprocessError) as e:
            bad += 1
            print(f"{name}: PROBLEM, {e}", flush=True)

    def provider():
        ask(cfg, [{"role": "user", "content": "Reply with the single word: ready"}], "Be brief.")
        return f"works ({PROVIDERS[cfg['provider']][0]}, {cfg['model']})"

    def microphone():
        if not shutil.which("parecord") or not shutil.which("pacat"):
            raise ProviderError("parecord or pacat not found; install pulseaudio-utils")
        p = subprocess.Popen(voice.RECORD, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        try:
            data = p.stdout.read(32000)
        finally:
            p.kill()
            p.wait()
        if not any(data):
            raise ProviderError("the microphone is silent or muted")
        return f"works (level {voice.level(data):.0f})"

    def speech():
        voice.synthesize(cfg["voice"], "Ready.")
        return "works"

    report("Provider", provider)
    if cfg.get("voice"):
        report("Microphone", microphone)
        report("Speech", speech)
    else:
        print("Voice: off")
    for card in widgets.Board(cfg).refresh():
        broken = card["rows"] and card["rows"][0]["label"] == "Error"
        bad += bool(broken)
        print(f"Widget {card['title']}: " + (f"PROBLEM, {card['rows'][0]['value']}" if broken else "works"))
    return 1 if bad else 0
