---
name: jarvis-theme
description: Change how the Jarvis Kit screen looks - colors, sizes, layout, the ring, or the language of its labels. Use when the user wants a different color, a bigger clock, another layout or a new screen language.
---

# Jarvis appearance

To add information to the screen, use the `jarvis-widget` skill. This one is only for looks.

Work in the repository, then run `./install.sh --no-setup` to update the installed copy. Changes made directly in the installed copy are lost at the next update.

## Where things are

`jarvis/hud.qml`, drawn for 1920x1080 and scaled to the real screen:

- Colors: `accent`, `ink`, `faint` at the top, and `#070a10` for the background. Inside the two `Canvas` items the same colors are written as `232,116,59` style numbers, so change them there too.
- Cards: `component Side`. Ring and sound bars: `Canvas` with the id `ring`. Clock: the `Column` after it. Text box: the last `Rectangle`.

`jarvis/hud.py`, `TEXTS`: the labels. To add a language, copy the `en` block, translate the values, and choose it in `Bridge.__init__`, where `lang` is set.

## Check your work

Look at the result before you say it is done. This draws the screen into a picture without opening a window:

```bash
~/.local/share/jarvis-kit/venv/bin/python tests/screenshot.py /tmp/jarvis.png
```

Check that text does not overlap, that it is readable on the dark background, and that a long answer still fits.

## Rules

- Keep `textFormat: Text.PlainText` on every text that comes from a widget or from the model.
- Keep Space (talk or stop), Enter (send) and Esc (close) working.
- The ring redraws about 30 times a second. Do not add heavy drawing to it.
