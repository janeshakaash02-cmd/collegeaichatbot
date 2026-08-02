import shutil, os
from pathlib import Path

BASE = Path(r"e:\poc-ai-college-faq-assistant")
CHROMA = BASE / "chroma_db"
FAQ = BASE / "data" / "college_faq.md"
GITIGNORE = BASE / ".gitignore"

if CHROMA.exists():
    shutil.rmtree(CHROMA, ignore_errors=True)
    print("Deleted chroma_db/")

if FAQ.exists():
    lines = FAQ.read_text(encoding="utf-8", errors="replace").splitlines()
    cutoff = None
    for i, line in enumerate(lines):
        if "# Expanded" in line and i > 50:
            cutoff = i
            break
    if cutoff is None:
        cutoff = min(len(lines), 490)
    trimmed = "\n".join(lines[:cutoff]).strip()
    FAQ.write_text(trimmed, encoding="utf-8")
    print(f"Trimmed FAQ: {len(lines)} -> {cutoff} lines, {FAQ.stat().st_size//1024} KB")

GITIGNORE.write_text("chroma_db/\n.env\n.venv/\nvenv/\n__pycache__/\n*.pyc\n.DS_Store\n", encoding="utf-8")
print("Updated .gitignore")
print("Done - ready for GitHub!")
