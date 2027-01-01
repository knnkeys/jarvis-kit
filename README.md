# Jarvis Kit

[Türkçe](README.tr.md)

A personal assistant for your Linux desktop. Talk to it or type, hear the answer, and fill its screen with your own widgets. You choose the AI provider.

![The Jarvis screen with sample data](docs/screen-en.png)

## Install

```bash
git clone https://github.com/knnkeys/jarvis-kit
cd jarvis-kit
./install.sh
```

The installer asks a few questions: the name of the assistant, your name, the language, the provider, your API key and the model. It tests the connection before saving. It installs into your home folder and never needs root. The screen is optional and takes about 260 MB.

You need Linux with a desktop, Python 3.10 or newer, and `pulseaudio-utils` for sound. On Debian and Ubuntu: `sudo apt install python3-venv pulseaudio-utils`

## Use

| Command | What it does |
| --- | --- |
| `jarvis` | Opens the screen |
| `jarvis chat` | Chat by typing in the terminal |
| `jarvis "question"` | Asks one question |
| `jarvis setup` | Changes the provider, key, model or voice |
| `jarvis check` | Tests the settings, microphone and widgets |
| `jarvis widget FILE` | Previews one widget |

On the screen: press **Space** to talk, and again to stop. Or type and press **Enter**. **Esc** closes it.

If you already have another command called `jarvis`, this one is installed as `jarvis-kit`.

## Providers

OpenAI, Anthropic (Claude), OpenRouter, Google Gemini, Ollama on your own computer, or any service that follows the OpenAI chat format. Providers charge you for use; Ollama is free and runs locally.

Voice is optional and uses Google Gemini speech, whichever provider you choose for the answers. It needs a Gemini key.

## Widgets

A widget is a small program that prints text. Save this as `~/.config/jarvis-kit/widgets/hello.py` and a card appears on the screen:

```python
# title: Hello
# side: right
# refresh: 60
print("Status | All good")
```

Three widgets are included: system, to-do list and weather. Any programming language works. The full format is in [the widget skill](.claude/skills/jarvis-widget/SKILL.md).

## Skills for Claude Code

If you use Claude Code, the installer can add these skills. Then you can simply say "add a card with my next calendar event".

| Skill | For |
| --- | --- |
| `jarvis-widget` | Adding a card to the screen |
| `jarvis-connection` | Letting Jarvis answer questions about your mail, calendar or notes |
| `jarvis-provider` | Changing or adding an AI provider, model or voice |
| `jarvis-theme` | Changing colors, layout and the screen language |
| `jarvis-troubleshoot` | Finding out why something does not work |

## Privacy

- Your key is stored in `~/.config/jarvis-kit/config.json`, readable only by your user account.
- Your questions go to the provider you chose. With voice on, recordings and spoken answers go to Google.
- The microphone is open only while you are talking. There is no wake word. `jarvis check` also opens it for one second.
- A widget's text is sent to the provider only if the widget contains `# share: yes`.
- The weather widget sends your city to open-meteo.com. Delete the file if you do not want that.
- Widgets are programs that run with your permissions. Add only ones you trust.

## Limits

- It answers questions. It does not control your computer.
- It starts speaking a few seconds after you finish, because speech is processed online.
- It remembers the last 20 exchanges, until you close it.

## Uninstall

```bash
rm -r ~/.local/share/jarvis-kit ~/.config/jarvis-kit
rm ~/.local/bin/jarvis   # or ~/.local/bin/jarvis-kit
```

This also deletes your settings and your own widgets. Skills, if added, are in `~/.claude/skills/jarvis-*`.

## Tests

`python3 tests/test_kit.py` runs everything against a fake service, without a key.

Developed together with Claude Code. MIT license.
