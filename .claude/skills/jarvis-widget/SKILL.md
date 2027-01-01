---
name: jarvis-widget
description: Create, change, test or remove a card (widget) on the Jarvis Kit screen. Use when the user asks for something to be shown on their Jarvis screen, such as mail counts, calendar, weather, prices, server status or notes.
---

# Jarvis widgets

A widget is one small program. Jarvis runs it on a timer and shows what it prints on a card. You do not need to read the Jarvis source code.

## Where

`${XDG_CONFIG_HOME:-~/.config}/jarvis-kit/widgets/`

- `.py` files run with Python. Any other file must be executable and start with a `#!` line.
- Files whose names start with `_` or `.` are ignored, and so are other non-executable files such as `todo.txt`.
- The running screen notices new, changed and deleted files by itself. No restart.

## Format

Settings are comment lines within the first 15 lines:

| Line | Meaning | Default |
| --- | --- | --- |
| `# title: Trains` | Card title | file name |
| `# side: left` | `left` or `right` column | `left` |
| `# refresh: 60` | Seconds between runs, at least 5 | `60` |
| `# order: 50` | Smaller numbers are higher up | `50` |
| `# share: yes` | The assistant may also read this card when it answers. Its text is then sent to the AI provider. See the `jarvis-connection` skill | not shared |

Output is plain text, one row per line:

- `label | value` makes a two-column row.
- A line without `|` uses the full width.
- At most 12 rows are shown. Keep labels under 15 characters and values under 60. No Markdown, HTML or colors.

These variables are available: `JARVIS_CITY`, `JARVIS_LANGUAGE`, `JARVIS_USER`. Any of them can be empty. The program must finish within 15 seconds. If it exits with an error, the last line of stderr is shown on the card.

## Example

```python
# title: Backup
# side: right
# refresh: 300
import time
from pathlib import Path

files = list(Path("~/backups").expanduser().glob("*.tar.gz"))
if files:
    newest = max(files, key=lambda f: f.stat().st_mtime)
    print(f"Last | {(time.time() - newest.stat().st_mtime) / 3600:.0f} hours ago")
    print(f"File | {newest.name}")
else:
    print("No backup found")
```

## Steps

1. If the data source is unclear, ask the user where the data comes from. Never fill a card with invented data.
2. Write the file. Use only the Python standard library unless the user agrees to install something.
3. Test it: `jarvis widget ~/.config/jarvis-kit/widgets/NAME.py`. If Jarvis was installed as `jarvis-kit`, use that command.
4. Fix it until the preview is right, then tell the user what the card shows and how often it updates.

## Rules

- Widgets only read. Do not make one that sends, deletes, buys or changes anything.
- Never write a password or key into a widget. Read it from a separate file with mode 600, and ask the user to put the value there themselves.
- Tell the user if the widget sends data to an outside service, and which data.
- Set a timeout of 10 seconds or less on every network request. Use `refresh: 300` or more for outside services.
- Anyone who can see the screen can read the card. Ask before showing private messages, customer names or money.
- To remove a widget, show the user which file it is, then delete it after they agree.
