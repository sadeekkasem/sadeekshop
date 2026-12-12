# -*- coding: utf-8 -*-
"""Test helper: builds the site like src/build.py, but pretends the products named in SIM_FILES (comma separated slugs) already have
their file uploaded (products.file_path set). Nothing is written to Supabase; it only changes what this one build reads.
    SIM_FILES=daily-autopost,masarifi python tests/build_sim.py <output folder>"""
import os, runpy, sys
from pathlib import Path
SRC = Path(__file__).resolve().parent.parent / "src"
sys.path.insert(0, str(SRC))
import catalog
_real = catalog.fetch_db
SIM = {s for s in os.environ.get("SIM_FILES", "").split(",") if s}
def _fake():
    rows = _real()
    if rows is None: return None
    for r in rows:
        if r.get("slug") in SIM and not r.get("file_path"):
            r["file_path"] = r["slug"] + "/v1-simulated.zip"
    return rows
catalog.fetch_db = _fake
catalog.PRODUCTS = catalog.load()  # catalog loads at import time, so load again with the simulated rows
sys.argv = [str(SRC / "build.py")] + sys.argv[1:]
runpy.run_path(str(SRC / "build.py"), run_name="__main__")
