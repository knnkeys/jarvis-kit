"""Draws the screen with sample data into a PNG, without opening a window: screenshot.py out.png [tr]"""
import os
import sys
from pathlib import Path
os.environ["QT_QPA_PLATFORM"] = "offscreen"
os.environ["QT_QUICK_BACKEND"] = "software"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from PySide6.QtCore import QTimer
from PySide6.QtQuick import QQuickWindow  # noqa: F401, gives the window its real type
from jarvis.hud import load

tr = "tr" in sys.argv[2:]
row = lambda *r: [{"label": a, "value": b} for a, b in r]
app, bridge, engine = load({"assistant_name": "Jarvis", "user_name": "Sam", "language": "Turkish" if tr else "English"})
window = engine.rootObjects()[0]
window.resize(1920, 1080)
bridge._update(dict(mode="speaking", level=.5,
    heard="Yarın ne yapacağım?" if tr else "What am I doing tomorrow?",
    answer="Saat onda toplantın var. Öğleden sonra boşsun, hava da güneşli görünüyor." if tr else "You have a meeting at ten. Your afternoon is free, and it looks sunny.",
    cards=[dict(title="Sistem" if tr else "System", side="left", rows=row(("Yük" if tr else "Load", "0.8"), ("Bellek" if tr else "Memory", "%41" if tr else "41% used"), ("Disk", "212 GB"))),
           dict(title="Yedek" if tr else "Backup", side="left", rows=row(("Son" if tr else "Last", "3 saat önce" if tr else "3 hours ago"))),
           dict(title="Yapılacaklar" if tr else "To do", side="right", rows=row(("", "Çiçekleri sula" if tr else "Water the plants"), ("", "Kitabı geri ver" if tr else "Return the library book"))),
           dict(title="Hava" if tr else "Weather", side="right", rows=row(("Bugün" if tr else "Today", "9° / 16°"), ("Yarın" if tr else "Tomorrow", "11° / 18°")))]))


def save():
    ok = window.grabWindow().save(sys.argv[1])
    print("saved" if ok else "failed", sys.argv[1], flush=True)
    os._exit(not ok)


QTimer.singleShot(900, save)
app.exec()
