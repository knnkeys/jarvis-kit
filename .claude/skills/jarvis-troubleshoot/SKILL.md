---
name: jarvis-troubleshoot
description: Find out why Jarvis Kit does not work - no sound, microphone not heard, key rejected, empty screen, broken widget or command not found. Use when the user says Jarvis is silent, does not hear them, shows an error or does not start.
---

# Jarvis troubleshooting

Start with `jarvis check` (or `jarvis-kit check`). It tests the provider, microphone, speech and every widget, and never prints a key. It records one second of sound to measure the level, does not save it or send it anywhere, and sends one short test message to the provider, so tell the user first.

| Result | Cause and fix |
| --- | --- |
| `command not found` | `~/.local/bin` is not in `PATH`, or the command is called `jarvis-kit` because another `jarvis` already existed |
| `HTTP 400` or `401` | Wrong or expired key. The user runs `jarvis setup` |
| `HTTP 402` or `429` | No credit, or the limit was reached. Check the provider's billing page |
| `HTTP 404` | The model no longer exists. Choose another in `jarvis setup` |
| `could not reach the service` | No internet connection. For Ollama: the service is not running |
| `parecord or pacat not found` | Install `pulseaudio-utils` |
| `the microphone is silent or muted` | See below |
| `jarvis` opens a text chat, not the screen | PySide6 is missing. Run `./install.sh --screen --no-setup` |
| A card says `Error` | `jarvis widget FILE` shows the same message. Run the file directly for the full error |

## Microphone

```bash
pactl get-default-source
pactl list short sources
pactl get-source-mute @DEFAULT_SOURCE@
```

Laptops often have two inputs: the built-in microphone and an empty headset socket. If the default is the wrong one, set the right one with `pactl set-default-source NAME`. Ask before changing it, because it affects every program.

If Jarvis stops listening too early or never stops, the room is loud. The limits are in `record` in `jarvis/voice.py`.

## Rules

- Do not print `config.json`. It contains keys.
- Change one thing, run the check again, and report the real result.
