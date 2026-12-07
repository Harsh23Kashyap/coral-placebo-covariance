"""Usage: with_receipt.py <receipt.json.gz> -- <command ...>. Runs one command and keeps a gzip receipt."""
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit"))

from prt import integrity  # noqa: E402


def main():
    receipt, sep, cmd = sys.argv[1], sys.argv[2], sys.argv[3:]
    if sep != "--" or not cmd:
        sys.exit(__doc__)
    rec = integrity.run_with_receipt(cmd, receipt, cwd=PKG, timeout=3600)
    sys.stdout.write(rec["stdout"])
    sys.stderr.write(rec["stderr"])
    sys.exit(rec["returncode"] if rec["returncode"] is not None else 124)


if __name__ == "__main__":
    main()
