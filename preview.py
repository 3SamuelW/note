"""Start the local MkDocs preview: python preview.py (Ctrl+C to stop)."""
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
local_packages = ROOT / '.local-packages'
if local_packages.exists():
    sys.path.insert(0, str(local_packages))

from mkdocs.__main__ import cli

if __name__ == '__main__':
    cli(['serve', '--dev-addr', '127.0.0.1:8766', *sys.argv[1:]])
