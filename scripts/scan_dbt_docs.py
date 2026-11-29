"""Scan the dbt docs snapshot for credentials, email addresses and local paths before it is published.

Used by scripts/build_dbt_docs.sh (with --root, which first replaces the repo's absolute path with
repo-relative paths and writes the file back) and by CI on the committed exports/dbt/index.html.
Standard library only.

Usage:
  python scripts/scan_dbt_docs.py exports/dbt/index.html          # check only; exit 1 if anything is found
  python scripts/scan_dbt_docs.py <html> --root <repo root>       # rewrite local paths, then check
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

PATTERNS = {
    "local path": r"/Users/[A-Za-z0-9._-]+|/home/[A-Za-z0-9._-]+/|[A-Z]:\\\\Users",
    "email": r"[A-Za-z0-9._%+-]+@(?!example\.com)[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
    "credential": r"private_key|BEGIN [A-Z ]*PRIVATE KEY|client_secret|refresh_token|access_token|password\"\s*:",
}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("html")
    parser.add_argument("--root", help="repo root to replace with repo-relative paths before scanning")
    args = parser.parse_args()
    path = Path(args.html)
    text = path.read_text(encoding="utf-8")
    if args.root:
        text = text.replace(args.root + "/", "").replace(args.root, ".")
    patterns = dict(PATTERNS)
    patterns["local path"] += "|" + re.escape(str(Path.home()))
    found = {k: sorted(set(re.findall(p, text)))[:5] for k, p in patterns.items()}
    found = {k: v for k, v in found.items() if v}
    if found:
        print(f"refusing to publish {path}: {found}", file=sys.stderr)
        return 1
    if args.root:
        path.write_text(text, encoding="utf-8")
    print(f"scan: no credentials, emails or local paths in {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
