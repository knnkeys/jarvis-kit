# title: To do
# side: right
# refresh: 5
# order: 10
# Shows the lines of todo.txt in this folder. Edit that file with any text editor.
from pathlib import Path

file = Path(__file__).with_name("todo.txt")
lines = [line.strip() for line in file.read_text(encoding="utf-8").splitlines() if line.strip()] if file.exists() else []
print("\n".join(lines[:10]) or "Write your tasks in widgets/todo.txt")
