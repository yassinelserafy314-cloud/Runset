# Builds the coach's system prompt (coach_config key "about") from coach/about_core.md + coach/knowledge.md.
# Prints SQL-safe text to stdout with --sql, else the plain prompt.
import pathlib,sys
root=pathlib.Path(__file__).resolve().parent.parent
txt=(root/'coach/about_core.md').read_text().strip()+'\n\n'+(root/'coach/knowledge.md').read_text().strip()+'\n'
if '--sql' in sys.argv: print("$about$"+txt+"$about$")
else: print(txt)
