"""
path_setup.py
-------------
Adds the project root (cv-cloud-aws/) to sys.path so that
`from app.utils.xxx import ...` works regardless of which
directory Streamlit uses as cwd when executing a page script.

Import this as the very first line in every page:
    import app.utils.path_setup  # noqa: F401
"""

import sys
from pathlib import Path

# Walk up from this file: app/utils/path_setup.py → app/utils → app → project root
_root = Path(__file__).resolve().parents[2]

if str(_root) not in sys.path:
    sys.path.insert(0, str(_root))
