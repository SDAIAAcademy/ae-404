"""Wrap exercise regions that sit at the top level of a cell in try/except NotImplementedError,
so the participants' notebook runs to its last cell. Idempotent."""
import sys
from pathlib import Path

for path in sys.argv[1:]:
    lines = Path(path).read_text(encoding="utf-8").split("\n")
    out, i = [], 0
    while i < len(lines):
        if lines[i] == "# BEGIN SOLUTION":
            j = lines.index("# END SOLUTION", i)
            out.append("try:")
            out += ["    " + l if l.strip() else l for l in lines[i:j + 1]]
            out.append("except NotImplementedError:")
            out.append('    print("✏️ exercise not done yet: the next cells use what exists")')
            i = j + 1
        else:
            out.append(lines[i])
            i += 1
    Path(path).write_text("\n".join(out), encoding="utf-8", newline="\n")
