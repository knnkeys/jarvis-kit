#!/usr/bin/env bash
# Jarvis installer. Copies the program into your home folder and starts the setup wizard. Never needs root.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
dest="${XDG_DATA_HOME:-$HOME/.local/share}/jarvis-kit"
bin="$HOME/.local/bin"

[ "$(id -u)" -ne 0 ] || { echo "Please run this as your normal user, not as root." >&2; exit 1; }
command -v python3 >/dev/null || { echo "Python 3.10 or newer is required." >&2; exit 1; }
python3 -c 'import sys; sys.exit(sys.version_info < (3, 10))' || { echo "Python 3.10 or newer is required." >&2; exit 1; }

command="jarvis"
if [ -e "$bin/jarvis" ] && ! grep -q "jarvis-kit launcher" "$bin/jarvis" 2>/dev/null; then
  command="jarvis-kit"
  echo "Another 'jarvis' command already exists, so this one will be called 'jarvis-kit'."
  if [ -e "$bin/jarvis-kit" ] && ! grep -q "jarvis-kit launcher" "$bin/jarvis-kit"; then
    echo "'$bin/jarvis-kit' also exists and is not ours. Nothing was changed." >&2; exit 1
  fi
fi

screen="ask"; skills="ask"; setup="yes"
for arg in "$@"; do
  case "$arg" in
    --screen) screen="yes" ;;
    --no-screen) screen="no" ;;
    --skills) skills="yes" ;;
    --no-skills) skills="no" ;;
    --no-setup) setup="no" ;;
    *) echo "Unknown option: $arg (use --screen, --no-screen, --skills, --no-skills or --no-setup)" >&2; exit 1 ;;
  esac
done
if [ "$screen" = "ask" ]; then
  read -r -p "Install the full-screen display? It downloads the PySide6 package. [Y/n] " reply
  case "$reply" in [Nn]*) screen="no" ;; *) screen="yes" ;; esac
fi

mkdir -p "$dest/jarvis" "$bin"
cp "$here"/jarvis/*.py "$here"/jarvis/*.qml "$dest/jarvis/"
python="python3"
if [ "$screen" = "yes" ]; then
  [ -x "$dest/venv/bin/python" ] || python3 -m venv "$dest/venv" || {
    echo "Could not create a virtual environment. On Debian or Ubuntu: sudo apt install python3-venv" >&2; exit 1; }
  "$dest/venv/bin/python" -m pip install --quiet --upgrade PySide6_Essentials
fi
[ ! -x "$dest/venv/bin/python" ] || python="$dest/venv/bin/python"

widgets="${XDG_CONFIG_HOME:-$HOME/.config}/jarvis-kit/widgets"
if [ ! -d "$widgets" ]; then mkdir -p "$widgets"; cp "$here"/widgets/*.py "$widgets/"; fi
printf '#!/usr/bin/env bash\n# jarvis-kit launcher\nPYTHONPATH=%q exec %q -m jarvis "$@"\n' "$dest" "$python" > "$bin/$command"
chmod 755 "$bin/$command"
echo "Installed: $bin/$command"

if [ "$skills" = "ask" ]; then
  skills="no"
  if command -v claude >/dev/null; then
    read -r -p "Add the Jarvis skills to Claude Code, so it can write widgets for you? [Y/n] " reply
    case "$reply" in [Nn]*) ;; *) skills="yes" ;; esac
  fi
fi
if [ "$skills" = "yes" ]; then
  mkdir -p "$HOME/.claude/skills"
  for skill in "$here"/.claude/skills/jarvis-*; do
    target="$HOME/.claude/skills/$(basename "$skill")"
    if [ -e "$target" ] && ! cmp -s "$skill/SKILL.md" "$target/SKILL.md"; then
      echo "Kept your own version of $target"
    else
      mkdir -p "$target"; cp "$skill/SKILL.md" "$target/"
    fi
  done
fi
case ":$PATH:" in *":$bin:"*) ;; *) echo "Note: $bin is not in your PATH. Add it, or run the full path above." ;; esac
echo
if [ "$setup" = "yes" ]; then "$bin/$command" setup; fi
