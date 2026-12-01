#!/usr/bin/env python3
"""يبني نسخة معاينة لـ claude.ai (بيانات مضمّنة، بلا fetch) من site/index.html. الاستخدام: python tools/build_preview.py out.html"""
import json, re, sys
from pathlib import Path
root = Path(__file__).resolve().parent.parent
h = (root / "site" / "index.html").read_text(encoding="utf-8")
data = json.dumps(json.loads((root / "site" / "data.json").read_text(encoding="utf-8")), ensure_ascii=False).replace("</", "<\\/")
h = re.sub(r"<!doctype html>\s*<html[^>]*>\s*<head>", "", h, flags=re.I)
h = re.sub(r'<meta charset[^>]*>\s*|<meta name="viewport"[^>]*>\s*', "", h)
h = h.replace("</head>", "").replace("<body>", "").replace("</body>", "").replace("</html>", "")
h = h.replace('<script src="config.js"></script>', "<script>window.RADAR_CONFIG={};window.__DATA__=" + data + ";</script>")
Path(sys.argv[1]).write_text(h.strip() + "\n", encoding="utf-8")
