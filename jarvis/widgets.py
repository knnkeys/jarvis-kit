"""Widgets are small programs in the widgets folder. What they print is shown on a card."""
import os
import re
import subprocess
import sys
import time
from pathlib import Path

from . import config


def folder() -> Path:
    return config.path().parent / "widgets"


def read(file: Path) -> dict:
    """Settings come from comment lines such as '# title: Weather' near the top of the file."""
    with open(file, encoding="utf-8", errors="replace") as f:
        head = "".join(line for _, line in zip(range(15), f))
    found = {k.lower(): v.strip() for k, v in re.findall(r"^\W*(title|side|refresh|order|share):(.*)$", head, re.M | re.I)}
    number = lambda key, default: int(found[key]) if found.get(key, "").isdecimal() else default
    return {"title": found.get("title") or file.stem, "side": "right" if found.get("side", "").lower() == "right" else "left",
            "refresh": max(5, number("refresh", 60)), "order": number("order", 50),
            "share": found.get("share", "").lower() == "yes"}


def run(file: Path, cfg: dict) -> list[dict]:
    """Each printed line is a row: 'label | value', or just text."""
    env = {**os.environ, "JARVIS_CITY": cfg.get("city", ""), "JARVIS_LANGUAGE": cfg.get("language", ""), "JARVIS_USER": cfg.get("user_name", "")}
    try:
        r = subprocess.run([sys.executable, str(file)] if file.suffix == ".py" else [str(file)], env=env, capture_output=True,
                           timeout=15, cwd=file.parent, stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        return [{"label": "", "value": "Took too long"}]
    except OSError:
        return [{"label": "", "value": "Cannot run; is the file executable?"}]
    if r.returncode:
        last = r.stderr.decode(errors="replace").strip().splitlines()
        return [{"label": "Error", "value": last[-1][:160] if last else f"exit code {r.returncode}"}]
    rows = []
    for line in r.stdout.decode(errors="replace").splitlines():
        if line.strip():
            left, bar, right = line.partition("|")
            rows.append({"label": left.strip()[:60] if bar else "", "value": (right if bar else left).strip()[:200]})
    return rows[:12]


class Board:
    """Runs each widget when it is due. New, changed and deleted files are noticed while running."""
    def __init__(self, cfg: dict):
        self.cfg, self.cards = cfg, {}

    def refresh(self, shared_only: bool = False) -> list[dict]:
        files = [f for f in sorted(folder().glob("*")) if f.is_file() and not f.name.startswith((".", "_")) and (f.suffix == ".py" or os.access(f, os.X_OK))]
        self.cards = {f: c for f, c in self.cards.items() if f in files}
        for f in files:
            if shared_only and not read(f)["share"]:
                continue
            changed, old = f.stat().st_mtime, self.cards.get(f)
            if not old or old["changed"] != changed or time.monotonic() >= old["due"]:
                info = read(f)
                self.cards[f] = {**info, "rows": run(f, self.cfg), "changed": changed, "due": time.monotonic() + info["refresh"]}
        return [{k: c[k] for k in ("title", "side", "rows", "share")} for c in sorted(self.cards.values(), key=lambda c: (c["order"], c["title"]))]


def shared(cards: list[dict]) -> str:
    """Only cards marked '# share: yes' are sent to the AI provider."""
    return "\n".join(f"[{c['title']}]\n" + "\n".join(f"{r['label']}: {r['value']}" if r["label"] else r["value"] for r in c["rows"])
                     for c in cards if c.get("share"))[:6000]
