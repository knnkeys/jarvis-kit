import importlib.util
import os
import sys

from . import check, config, setup, widgets
from .chat import Chat
from .providers import ProviderError

USAGE = """usage:
  jarvis                 open the screen (or a text chat if the screen is not installed)
  jarvis chat            chat by typing in the terminal
  jarvis "question"      ask one question
  jarvis setup           choose a provider, key and model again
  jarvis widget FILE     run one widget and show what its card will contain
  jarvis check           test the settings, the provider, the microphone and the widgets"""


def main() -> int:
    args = sys.argv[1:]
    if args and args[0] in ("-h", "--help"):
        print(USAGE)
        return 0
    if args == ["setup"]:
        setup.run()
        return 0
    cfg = config.load()
    if len(args) == 2 and args[0] == "widget":
        return check.widget(args[1], cfg or {})
    if args == ["check"]:
        return check.everything(cfg)
    if not cfg:
        setup.run()
        cfg = config.load()
    if not args and importlib.util.find_spec("PySide6") and (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")):
        from .hud import run
        return run(cfg)
    board = widgets.Board(cfg)
    chat = Chat(cfg, lambda: widgets.shared(board.refresh(shared_only=True)))
    if args and args != ["chat"]:
        print(chat.say(" ".join(args)))
        return 0
    print(f"{cfg['assistant_name']} is ready. Type 'exit' to leave.")
    while (text := input("> ").strip()) not in ("exit", "quit"):
        if not text:
            continue
        try:
            print(chat.say(text))
        except ProviderError as e:
            print(f"Error: {e}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except ProviderError as e:
        sys.exit(f"Error: {e}")
    except (KeyboardInterrupt, EOFError):
        print()
        sys.exit(130)
