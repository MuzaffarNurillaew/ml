"""Open every page of the Streamlit app headlessly and fail on any exception.

Usage: uv run python scripts/check_app.py      (or: make check-app)
"""

import sys
import time
from pathlib import Path

from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))  # pages import app/common.py, as under `streamlit run app/Home.py`
pages = [ROOT / "app" / "Home.py"] + sorted((ROOT / "app" / "pages").glob("*.py"))
failed = False
for page in pages:
    start = time.time()
    app = AppTest.from_file(str(page), default_timeout=120).run()
    if app.exception:
        failed = True
        print(f"FAIL {page.name}: {app.exception[0].message}")
    else:
        print(f"ok   {page.name} ({time.time() - start:.1f} s)")
sys.exit(1 if failed else 0)
