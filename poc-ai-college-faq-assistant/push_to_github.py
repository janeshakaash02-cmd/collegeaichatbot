"""Push project to GitHub via subprocess."""
import subprocess, sys, os

BASE = r"e:\poc-ai-college-faq-assistant"

def run(cmd, cwd=BASE):
    result = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, shell=True)
    print(f"CMD: {cmd}")
    print(f"OUT: {result.stdout.strip()}")
    if result.stderr.strip():
        print(f"ERR: {result.stderr.strip()}")
    return result

# Check if git is initialized
r = run("git status")
if "not a git repository" in r.stderr.lower() or "not a git repository" in r.stdout.lower():
    run("git init")
    run('git config user.email "user@example.com"')
    run('git config user.name "College FAQ User"')

run("git status")
run("git add .")
run('git commit -m "College FAQ Assistant - initial commit"')
run("git remote -v")

print("\nDone! Now you need to:")
print("1. Create a repo on GitHub (github.com/new)")
print("2. Run: git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git")
print("3. Run: git push -u origin main")
