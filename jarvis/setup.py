"""The setup wizard: asks a few questions and saves the answers."""
from getpass import getpass

from . import config, voice
from .providers import PROVIDERS, ProviderError, ask, check_url, models


def prompt(question: str, default: str = "") -> str:
    while True:
        answer = input(f"{question}{f' [{default}]' if default else ''}: ").strip() or default
        if answer:
            return answer
        print("  Please type an answer.")


def choose_provider() -> str:
    names = list(PROVIDERS)
    print("\nWhich AI provider do you want to use?")
    for i, name in enumerate(names, 1):
        print(f"  {i}) {PROVIDERS[name][0]}")
    while True:
        answer = prompt("Number", "1").lower()
        if answer in names:
            return answer
        if answer.isdecimal() and 1 <= int(answer) <= len(names):
            return names[int(answer) - 1]
        print(f"  Please type a number from 1 to {len(names)}.")


def choose_model(cfg: dict, found: list[str]) -> str:
    if not found:
        return prompt("Model name")
    while True:
        text = input(f"\n{len(found)} models available. Type part of a name to search, or press Enter to list them: ").strip().lower()
        if text in (m.lower() for m in found):
            return next(m for m in found if m.lower() == text)
        hits = [m for m in found if text in m.lower()]
        if not hits:
            print("  Nothing matched.")
            continue
        for i, m in enumerate(hits[:30], 1):
            print(f"  {i}) {m}")
        if len(hits) > 30:
            print(f"  ... and {len(hits) - 30} more. Search to narrow the list.")
        answer = input("Number (Enter to search again): ").strip()
        if answer.isdecimal() and 1 <= int(answer) <= min(len(hits), 30):
            return hits[int(answer) - 1]


def connect() -> dict:
    """Provider, key and model. Repeats until the service accepts them."""
    while True:
        name = choose_provider()
        _, url, keys = PROVIDERS[name]
        cfg = {"provider": name, "base_url": url, "api_key": ""}
        try:
            if name == "custom":
                cfg["base_url"] = check_url(prompt("API address, for example https://example.com/v1"))
            if keys:
                print(f"\nYou can create a key here: {keys}")
            if name != "ollama":
                optional = " (Enter if none)" if name == "custom" else ""
                cfg["api_key"] = getpass(f"API key{optional}, hidden while you type: ").strip()
                if not cfg["api_key"] and name != "custom":
                    print("  A key is required for this provider.")
                    continue
            print("Checking the connection...")
            try:
                found = models(cfg)
            except ProviderError as e:
                if name != "custom":
                    raise
                print(f"  No model list: {e}. You can type the model name yourself.")
                found = []
            if name == "ollama" and not found:
                raise ProviderError("Ollama has no models yet; download one with 'ollama pull'")
            cfg["model"] = choose_model(cfg, found)
            print("Sending one short test message...")
            ask(cfg, [{"role": "user", "content": "Reply with the single word: ready"}], "Be brief.")
            print("  It works.")
            return cfg
        except ProviderError as e:
            print(f"  That did not work: {e}. Let's try again.")


def choose_voice(cfg: dict) -> dict | None:
    print("\nVoice lets you talk to your assistant and hear the answers. It uses Google Gemini speech,"
          "\nso your recordings and the spoken answers are sent to Google. The microphone is open only while you talk.")
    while prompt("Turn on voice? (y/n)", "y").lower()[0] == "y":
        key = cfg["api_key"] if cfg["provider"] == "gemini" else ""
        if not key:
            print(f"You need a Gemini key for this: {PROVIDERS['gemini'][2]}")
            key = getpass("Gemini API key, hidden while you type: ").strip()
        settings = {"api_key": key, **voice.DEFAULTS}
        try:
            print("Creating a short voice sample...")
            voice.synthesize(settings, "Ready.")
            print("  Voice works.")
            return settings
        except ProviderError as e:
            print(f"  That did not work: {e}.")
    return None


def run() -> None:
    print("Jarvis setup\nPress Ctrl+C at any time to stop. Nothing is saved until the end.\n")
    old = config.load() or {}
    cfg = {"assistant_name": prompt("Name of your assistant", old.get("assistant_name", "Jarvis")),
           "user_name": prompt("What should it call you?", old.get("user_name", "")),
           "language": prompt("Which language should it answer in?", old.get("language", "English")),
           "city": input("Your city, optional" + (f" [{old['city']}]" if old.get("city") else "") + ": ").strip() or old.get("city", "")}
    cfg |= connect()
    cfg["voice"] = choose_voice(cfg)
    print(f"\nSaved to {config.save(cfg)}. Only your user account can read it.")
    print(f"Done. Run the same command without 'setup' to talk to {cfg['assistant_name']}.")
