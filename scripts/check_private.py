#!/usr/bin/env python3
"""Stop personal details from being published. Everything here is public, so examples must be made up.

It catches common shapes, not everything. Read each page too. Never list real private values in this file.
"""

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SAFE_HOSTS = r"(?:[\w-]+\.)*(?:example\.(?:com|org|net)|github\.com|w3\.org)"
RULES = {
    "email address": r"[\w.+-]+@(?:[\w-]+\.)+[A-Za-z]{2,}",
    "web address (use example.com, or add a public docs site to PUBLIC_DOCS)": r"https?://[^\s)>\"'`]+",
    "real-looking domain": r"\b(?:[\w-]+\.)+(?:com|dev|net|org|io|app|me|cloud|xyz|local)\b",
    "IP address": r"\b(?:\d{1,3}\.){3}\d{1,3}\b",
    "home folder": r"/(?:Users|home)/[\w.-]+|~/[\w.-]+|[A-Z]:\\Users\\",
    "ID": r"\b[0-9a-fA-F]{8}-(?:[0-9a-fA-F]{4}-){3}[0-9a-fA-F]{12}\b",
    "key or token": r"\beyJ[\w-]{8,}|\b(?:gh[pousr]_|github_pat_|sk-|xox[abp]-|AKIA)[\w-]{8,}|PRIVATE KEY|\b[0-9a-fA-F]{32,}\b|\b(?=\w*\d)(?=\w*[a-z])(?=\w*[A-Z])\w{32,}\b",
}
PUBLIC_DOCS = (
    "developers.cloudflare.com", "docs.docker.com", "docs.python.org", "docs.github.com",
    "www.rfc-editor.org", "www.sqlite.org", "www.postgresql.org", "developer.mozilla.org",
    "en.wikipedia.org", "learn.microsoft.com",
)
SAFE_IPS = re.compile(r"127\.0\.0\.1|0\.0\.0\.0|192\.0\.2\.\d+|198\.51\.100\.\d+|203\.0\.113\.\d+")


def allowed(kind, found):
    if kind == "email address":
        return bool(re.fullmatch(rf".+@{SAFE_HOSTS}", found))
    if kind == "IP address":
        return bool(SAFE_IPS.fullmatch(found))
    if kind.startswith(("web address", "real-looking")):
        host = re.sub(r"^https?://", "", found).split("/")[0].split(":")[0]
        return host in PUBLIC_DOCS or bool(re.fullmatch(SAFE_HOSTS, host))
    return False


def main():
    listed = subprocess.run(
        ["git", "ls-files", "-co", "--exclude-standard"], cwd=ROOT, check=True, capture_output=True, text=True
    ).stdout.splitlines()
    problems = 0
    for name in listed:
        path = ROOT / name
        if name == "scripts/check_private.py" or not path.is_file():
            continue
        try:
            lines = path.read_text().splitlines()
        except UnicodeDecodeError:
            print(f"{name}: not text, so it can't be checked")
            problems += 1
            continue
        for number, line in enumerate(lines, 1):
            for kind, pattern in RULES.items():
                if any(not allowed(kind, m[0]) for m in re.finditer(pattern, line)):
                    print(f"{name}:{number}: {kind}")
                    problems += 1
    if problems:
        sys.exit(f"{problems} possible private detail(s). Nothing should be published until they're gone.")
    print(f"No private details found in {len(listed)} files.")


if __name__ == "__main__":
    main()
