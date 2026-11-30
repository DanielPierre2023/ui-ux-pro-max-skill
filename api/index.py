"""Vercel Python entry point: exposes the WSGI app from service/app.py.

All /api/* routes are rewritten here by vercel.json; routing happens in
service/app.py so new endpoints never need extra Vercel config.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from service.app import app  # noqa: E402,F401
