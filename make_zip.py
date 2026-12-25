# -*- coding: utf-8 -*-
"""Package the source code (excluding the large raw data folder) for GitHub upload."""
import os, zipfile

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(ROOT), "mitbih_arrhythmia_code.zip")
EXCLUDE_DIRS = {"data", "__pycache__", "preview"}
EXCLUDE_EXT = {".pyc", ".log"}

with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in EXCLUDE_DIRS]
        for fn in filenames:
            if os.path.splitext(fn)[1] in EXCLUDE_EXT:
                continue
            full = os.path.join(dirpath, fn)
            arc = os.path.join("mitbih_arrhythmia", os.path.relpath(full, ROOT))
            z.write(full, arc)
print("zip:", OUT)
