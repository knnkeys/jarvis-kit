"""The full-screen display."""
import json
import sys
import threading
from pathlib import Path

from PySide6.QtCore import Property, QObject, QUrl, Signal, Slot
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine

from . import voice, widgets
from .chat import Chat
from .providers import ProviderError

TEXTS = {
    "en": dict(idle="Ready", listening="Listening", thinking="Thinking", speaking="Speaking", hint="Type here", talk="Space: talk",
               stop="Space: stop", quit="Esc: close", silent="I did not hear anything", novoice="Voice is off. Run setup to turn it on.", nowidgets="No widgets yet"),
    "tr": dict(idle="Hazır", listening="Dinliyor", thinking="Düşünüyor", speaking="Konuşuyor", hint="Buraya yaz", talk="Boşluk: konuş",
               stop="Boşluk: sustur", quit="Esc: kapat", silent="Bir şey duymadım", novoice="Ses kapalı. Açmak için kurulumu yeniden çalıştır.", nowidgets="Henüz widget yok"),
}


class Bridge(QObject):
    changed = Signal()
    incoming = Signal(dict)  # from worker threads to the screen

    def __init__(self, cfg: dict):
        super().__init__()
        self.cfg, self.chat = cfg, Chat(cfg, lambda: widgets.shared(self.state["cards"]))
        self.lang = "tr" if cfg.get("language", "").lower().startswith(("tr", "tur", "tür")) else "en"
        self.state = {"mode": "idle", "heard": "", "answer": "", "level": 0., "cards": []}
        self.stop, self.closing = threading.Event(), threading.Event()
        self.incoming.connect(self._update)

    def start_widgets(self):
        def loop():
            board, last = widgets.Board(self.cfg), None
            while not self.closing.is_set():
                cards = board.refresh()
                if cards != last:
                    last = cards
                    self.incoming.emit({"cards": cards})
                self.closing.wait(1)
        threading.Thread(target=loop, daemon=True).start()

    @Slot(dict)
    def _update(self, values):
        self.state.update(values)
        self.changed.emit()

    def _work(self, typed: str | None):
        put = lambda **k: self.incoming.emit(k)
        meter = lambda x: put(level=x)
        speech = self.cfg.get("voice")
        try:
            text = typed
            if text is None:
                audio = voice.record(self.stop, meter)
                self.stop.clear()
                put(mode="thinking")
                text = voice.transcribe(speech, audio) if audio else ""
                if not text:
                    return put(answer=TEXTS[self.lang]["silent"])
            put(heard=text, mode="thinking")
            answer = self.chat.say(text)
            put(answer=answer)
            if speech and not self.stop.is_set():
                put(mode="speaking")
                voice.speak(speech, answer, self.stop, meter)
        except ProviderError as e:
            put(answer=f"Error: {e}")
        finally:
            put(mode="idle", level=0.)

    def _begin(self, typed: str | None, mode: str):
        self.stop.clear()
        self._update({"mode": mode, "answer": "", "heard": typed or ""})
        threading.Thread(target=self._work, args=(typed,), daemon=True).start()

    @Slot()
    def talk(self):
        """Space: start listening, or stop whatever is going on."""
        if self.state["mode"] != "idle":
            self.stop.set()
        elif self.cfg.get("voice"):
            self._begin(None, "listening")
        else:
            self._update({"answer": TEXTS[self.lang]["novoice"]})

    @Slot(str, result=bool)
    def send(self, text):
        if self.state["mode"] != "idle" or not text.strip():
            return False
        self._begin(text.strip(), "thinking")
        return True

    data = Property(str, lambda self: json.dumps(self.state), notify=changed)
    texts = Property(str, lambda self: json.dumps(TEXTS[self.lang]), constant=True)
    language = Property(str, lambda self: self.lang, constant=True)


def load(cfg: dict):
    app = QGuiApplication.instance() or QGuiApplication(sys.argv[:1])
    bridge, engine = Bridge(cfg), QQmlApplicationEngine()
    engine.rootContext().setContextProperty("bridge", bridge)
    engine.load(QUrl.fromLocalFile(str(Path(__file__).with_name("hud.qml"))))
    if not engine.rootObjects():
        raise SystemExit("The display could not be opened.")
    return app, bridge, engine


def run(cfg: dict) -> int:
    app, bridge, engine = load(cfg)
    bridge.start_widgets()
    engine.rootObjects()[0].showFullScreen()
    code = app.exec()
    bridge.closing.set()
    bridge.stop.set()
    return code
