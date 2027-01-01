---
name: jarvis-provider
description: Switch Jarvis Kit to another AI provider or model, or add support for a new one. Use when the user wants Jarvis to use OpenAI, Claude, OpenRouter, Gemini, Ollama or another service, or to change its model, name, language or voice.
---

# Jarvis providers and settings

## Switching

Ask the user to run `jarvis setup` in their own terminal. The wizard asks for the provider, key, model and voice, tests them, and saves only at the end. Do not run it for them and do not ask them to paste a key into the chat: the key would end up in the conversation.

Services that follow the OpenAI chat format need no code. Choose "Other OpenAI-compatible service" in the wizard and type the address that ends before `/chat/completions`, for example `https://example.com/v1`.

## Changing one setting

The settings are in `${XDG_CONFIG_HOME:-~/.config}/jarvis-kit/config.json`. The file contains keys, so do not print it or read it whole. Change one field with a short script and keep the file mode at 600:

```bash
python3 - <<'PY'
import json, os, pathlib
f = pathlib.Path(os.environ.get("XDG_CONFIG_HOME") or pathlib.Path.home() / ".config") / "jarvis-kit/config.json"
c = json.loads(f.read_text())
c["model"] = "NEW-MODEL"
t = f.with_suffix(".tmp")
t.touch(mode=0o600)
t.write_text(json.dumps(c, ensure_ascii=False, indent=2))
t.replace(f)
PY
```

Fields: `assistant_name`, `user_name`, `language`, `city`, `provider`, `base_url`, `model`, and `voice` with `listen_model`, `speak_model`, `voice`. Restart Jarvis afterwards and run `jarvis check`.

Look up model names in the provider's current documentation. Do not guess them from memory.

## Adding a provider to the code

All provider code is in `jarvis/providers.py` of the repository, not in the installed copy.

1. If it uses the OpenAI format, add one line to `PROVIDERS`: name, label, base URL, page where keys are created.
2. If it uses another format, add a branch to `_call` (headers) and `ask` (request and answer), as is done for `anthropic`.
3. Keep these protections: redirects are not followed, plain `http://` is allowed only for this computer, and error messages never contain the key.
4. Add the format to the fake service in `tests/test_kit.py` and run `python3 tests/test_kit.py`.
5. Run `./install.sh --no-setup` to update the installed copy.
