#!/usr/bin/env python3
"""Empaqueta FIDELITY OS X en un único instalador .sh."""
import base64, io, os, shutil, subprocess, sys, tarfile

NOMBRE = "FIDELITY OS X"
VERSION = "1.0"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
STAGE = os.path.join(HERE, "stage")
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "dist", "fidelity-os-x.sh")

shutil.rmtree(STAGE, ignore_errors=True)
os.makedirs(os.path.join(STAGE, "share"))
os.makedirs(os.path.join(STAGE, "theme"))
os.makedirs(os.path.join(STAGE, "icons"))
os.makedirs(os.path.join(STAGE, "panel"))
shutil.copy(os.path.join(ROOT, "src", "panel", "fidelity-menu.vala"), os.path.join(STAGE, "panel"))
py = sys.executable
subprocess.run([py, os.path.join(HERE, "make_icons.py"), os.path.join(STAGE, "icons", "FIDELITY")], check=True)
subprocess.run([py, os.path.join(HERE, "make_cursors.py"), os.path.join(STAGE, "icons", "FIDELITY-cursors")], check=True)
shutil.copy(os.path.join(ROOT, "src", "fidelity-launcher.py"), os.path.join(STAGE, "share"))
shutil.copy(os.path.join(ROOT, "LICENSE"), os.path.join(STAGE, "share"))
shutil.copy(os.path.join(HERE, "out", "fidelity-wallpaper.jpg"), os.path.join(STAGE, "share"))
for name in ("gtk3.css", "gtk4.css"):
    shutil.copy(os.path.join(ROOT, "src", "theme", name), os.path.join(STAGE, "theme"))

buf = io.BytesIO()
with tarfile.open(fileobj=buf, mode="w:gz", compresslevel=9) as tar:
    for entry in ("share", "theme", "icons", "panel"):
        tar.add(os.path.join(STAGE, entry), arcname=entry)
payload = base64.encodebytes(buf.getvalue()).decode()

template = open(os.path.join(HERE, "installer_template.sh")).read()
script = template.replace("@NOMBRE@", NOMBRE).replace("@VERSION@", VERSION) + payload
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w") as f:
    f.write(script)
os.chmod(OUT, 0o755)
print(f"{OUT}: {os.path.getsize(OUT) / 1024:.0f} KB")
