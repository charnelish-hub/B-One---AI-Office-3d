#!/usr/bin/env python3
"""Pasang bridge Hub ke proyek Marketing Studio 3D.
Pemakaian:  python3 hub/apply_marketing_patch.py /path/ke/marketing-office
Menyalin marketing-bridge.js ke public/hub-bridge.js dan menambahkan <script> ke public/index.html (idempoten)."""
import shutil, sys
from pathlib import Path
if len(sys.argv) != 2:
    sys.exit(__doc__)
mk = Path(sys.argv[1]) / "public"
if not (mk / "index.html").is_file():
    sys.exit("public/index.html tidak ditemukan di " + str(mk))
shutil.copyfile(Path(__file__).with_name("marketing-bridge.js"), mk / "hub-bridge.js")
html = (mk / "index.html").read_text(encoding="utf-8")
tag = '<script src="/hub-bridge.js" defer></script>'
if tag not in html:
    html = html.replace("</body>", "  " + tag + "\n</body>", 1)
    (mk / "index.html").write_text(html, encoding="utf-8")
print("OK: bridge terpasang di", mk)
