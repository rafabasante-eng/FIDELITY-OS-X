#!/usr/bin/env python3
"""Genera el tema de iconos FIDELITY: iconos originales en SVG para las
aplicaciones de elementary OS y las carpetas. Lo que no está aquí se hereda
del tema de elementary instalado en el sistema (no se copia nada).

Uso: python3 make_icons.py <carpeta_salida>
Licencia MIT.
"""
import math
import os
import sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "FIDELITY"
_uid = [0]


def uid(prefix):
    _uid[0] += 1
    return f"{prefix}{_uid[0]}"


def squircle(cx=64, cy=64, r=50, n=5.0, steps=96):
    """Contorno de "supercírculo": la forma redondeada de los iconos."""
    pts = []
    for i in range(steps):
        t = 2 * math.pi * i / steps
        c, s = math.cos(t), math.sin(t)
        x = cx + r * math.copysign(abs(c) ** (2 / n), c)
        y = cy + r * math.copysign(abs(s) ** (2 / n), s)
        pts.append(f"{x:.2f},{y:.2f}")
    return "M" + " L".join(pts) + " Z"


TILE = squircle()


def svg(body, defs=""):
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128" viewBox="0 0 128 128">'
        f"<defs>{defs}</defs>{body}</svg>\n"
    )


def tile(top, bottom, glyph, extra_defs=""):
    """Baldosa con volumen: degradado, brillo superior, sombra interior en la
    base, borde fino y sombra proyectada; el dibujo lleva su propia sombra."""
    g = uid("g")
    f = uid("f")
    hl = uid("h")
    sh = uid("sh")
    gs = uid("gs")
    rim = uid("r")
    defs = (
        f'<linearGradient id="{g}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/></linearGradient>'
        f'<linearGradient id="{hl}" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#fff" stop-opacity="0.42"/>'
        '<stop offset="0.42" stop-color="#fff" stop-opacity="0.04"/>'
        '<stop offset="0.5" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        f'<linearGradient id="{sh}" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0.6" stop-color="#000" stop-opacity="0"/>'
        '<stop offset="1" stop-color="#000" stop-opacity="0.22"/></linearGradient>'
        f'<linearGradient id="{rim}" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#fff" stop-opacity="0.65"/>'
        '<stop offset="0.25" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        f'<filter id="{f}" x="-20%" y="-20%" width="140%" height="140%">'
        '<feGaussianBlur stdDeviation="2.6"/></filter>'
        f'<filter id="{gs}" x="-20%" y="-20%" width="140%" height="140%">'
        '<feColorMatrix type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 0.30 0"/>'
        '<feGaussianBlur stdDeviation="1.4"/><feOffset dy="2"/></filter>' + extra_defs
    )
    body = (
        f'<path d="{TILE}" transform="translate(0 3)" fill="#000" opacity="0.32" filter="url(#{f})"/>'
        f'<path d="{TILE}" fill="url(#{g})"/>'
        f'<path d="{TILE}" fill="url(#{sh})"/>'
        f'<path d="{TILE}" fill="url(#{hl})"/>'
        f'<g filter="url(#{gs})">{glyph}</g>'
        + glyph +
        f'<path d="{TILE}" fill="none" stroke="url(#{rim})" stroke-width="1.6"/>'
        f'<path d="{TILE}" fill="none" stroke="#000" stroke-opacity="0.16" stroke-width="1"/>'
    )
    return svg(body, defs)


W = "#ffffff"


def gear_path(cx, cy, r_out, r_in, teeth, hole):
    pts = []
    for i in range(teeth * 4):
        a = 2 * math.pi * i / (teeth * 4) - math.pi / 2
        r = r_out if i % 4 in (1, 2) else r_in
        pts.append(f"{cx + r * math.cos(a):.2f},{cy + r * math.sin(a):.2f}")
    outer = "M" + " L".join(pts) + " Z"
    inner = (f"M{cx + hole},{cy} A{hole},{hole} 0 1,0 {cx - hole},{cy} "
             f"A{hole},{hole} 0 1,0 {cx + hole},{cy} Z")
    return outer + " " + inner


# ------------------------------------------------------------------ aplicaciones

def icon_files():
    glyph = (
        f'<path d="M34 46 q0-6 6-6 h16 l6 6 h26 q6 0 6 6 v30 q0 6-6 6 H40 q-6 0-6-6 Z" fill="{W}" opacity="0.95"/>'
        '<path d="M34 56 h60 v26 q0 6-6 6 H40 q-6 0-6-6 Z" fill="#cfe8ff"/>'
    )
    return tile("#5cc4ff", "#1c7cf2", glyph)


def icon_web():
    glyph = (
        f'<circle cx="64" cy="64" r="30" fill="none" stroke="{W}" stroke-width="5"/>'
        f'<ellipse cx="64" cy="64" rx="13" ry="30" fill="none" stroke="{W}" stroke-width="4"/>'
        f'<path d="M36 54 h56 M36 74 h56" stroke="{W}" stroke-width="4" stroke-linecap="round"/>'
        f'<path d="M64 34 v60" stroke="{W}" stroke-width="4"/>'
    )
    return tile("#38d0ff", "#1864e0", glyph)


def icon_mail():
    glyph = (
        '<rect x="28" y="40" width="72" height="48" rx="7" fill="#ffffff" stroke="#c7c7cc" stroke-width="1.5"/>'
        '<path d="M32 45 L64 67 L96 45" fill="none" stroke="#3a7bd5" stroke-width="4.5" stroke-linejoin="round" stroke-linecap="round"/>'
        '<rect x="80" y="30" width="18" height="20" rx="2" fill="#ff5a4f" stroke="#ffffff" stroke-width="2" stroke-dasharray="3 2"/>'
    )
    return tile("#e8f1ff", "#b9d2f5", glyph)


def icon_tasks():
    rows = ""
    colors = ["#ff453a", "#ff9f0a", "#0a84ff"]
    for i, c in enumerate(colors):
        y = 42 + i * 22
        if i == 0:
            rows += (f'<circle cx="40" cy="{y}" r="8" fill="{c}"/>'
                     f'<path d="M36 {y} l3 3 l6 -6" fill="none" stroke="{W}" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>')
        else:
            rows += f'<circle cx="40" cy="{y}" r="7" fill="none" stroke="{c}" stroke-width="3"/>'
        rows += f'<rect x="56" y="{y - 3}" width="{38 - i * 6}" height="6" rx="3" fill="#c7c7cc"/>'
    return tile("#ffffff", "#e9e9ee", rows)


def icon_calendar():
    dots = ""
    for r in range(3):
        for c in range(4):
            x, y = 38 + c * 17, 62 + r * 13
            color = "#ff3b30" if (r, c) == (1, 2) else "#48484a"
            dots += f'<circle cx="{x}" cy="{y}" r="4.2" fill="{color}"/>'
    glyph = (
        f'<path d="M18 40 Q18 15 40 14 H88 Q110 15 110 40 V46 H18 Z" fill="#ff3b30"/>'
        f'<rect x="38" y="24" width="52" height="8" rx="4" fill="{W}" opacity="0.9"/>' + dots
    )
    return tile("#ffffff", "#ececf1", glyph)


def icon_music():
    glyph = (
        '<circle cx="64" cy="64" r="34" fill="#1d1b3a"/>'
        '<circle cx="64" cy="64" r="27" fill="none" stroke="#fff" stroke-opacity="0.12" stroke-width="1.5"/>'
        '<circle cx="64" cy="64" r="20" fill="none" stroke="#fff" stroke-opacity="0.12" stroke-width="1.5"/>'
        '<circle cx="64" cy="64" r="12" fill="#ffb340"/>'
        f'<path d="M62 52 L72 50 V66" fill="none" stroke="{W}" stroke-width="3" stroke-linejoin="round"/>'
        f'<path d="M62 52 V70" stroke="{W}" stroke-width="3"/>'
        f'<circle cx="59" cy="70" r="3.5" fill="{W}"/><circle cx="69" cy="66" r="3.5" fill="{W}"/>'
    )
    return tile("#8a7bff", "#4b2fd1", glyph)


def icon_videos():
    holes = "".join(
        f'<rect x="{x}" y="{y}" width="8" height="6" rx="1.5" fill="#fff" opacity="0.35"/>'
        for x in (24, 96) for y in (34, 50, 66, 82))
    glyph = holes + f'<path d="M54 44 L82 64 L54 84 Z" fill="{W}" stroke="{W}" stroke-width="6" stroke-linejoin="round"/>'
    return tile("#3a3a3e", "#0c0c0e", glyph)


def icon_photos():
    glyph = (
        '<circle cx="82" cy="44" r="9" fill="#ffd60a"/>'
        f'<path d="M24 92 L50 58 L64 74 L76 62 L104 92 Z" fill="{W}"/>'
        '<path d="M50 58 L57 67 L50 64 L44 66 Z" fill="#d8ecff"/>'
    )
    return tile("#70d7ff", "#2f7fee", glyph)


def icon_appcenter():
    glyph = (
        f'<path d="M50 46 v-6 a14 14 0 0 1 28 0 v6" fill="none" stroke="{W}" stroke-width="5"/>'
        f'<path d="M34 46 H94 L90 92 q-1 6-7 6 H45 q-6 0-7-6 Z" fill="{W}"/>'
        '<path d="M64 58 V82 M54 72 L64 82 L74 72" fill="none" stroke="#1a82f5" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>'
    )
    return tile("#4ec6ff", "#126ce8", glyph)


def icon_terminal():
    glyph = (
        '<path d="M18 36 Q18 15 40 14 H88 Q110 15 110 36 V38 H18 Z" fill="#fff" opacity="0.08"/>'
        f'<path d="M34 54 L48 64 L34 74" fill="none" stroke="{W}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<path d="M54 76 H76" stroke="{W}" stroke-width="5" stroke-linecap="round"/>'
    )
    return tile("#3a3a3c", "#151517", glyph)


def icon_code():
    glyph = (
        f'<path d="M48 46 L32 64 L48 82 M80 46 L96 64 L80 82" fill="none" stroke="{W}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<path d="M70 40 L58 88" stroke="{W}" stroke-width="5" stroke-linecap="round" opacity="0.85"/>'
    )
    return tile("#6e6cf0", "#3230a8", glyph)


def icon_settings():
    glyph = (
        f'<path d="{gear_path(64, 64, 36, 28, 12, 11)}" fill="#ffffff" fill-rule="evenodd"/>'
        '<circle cx="64" cy="64" r="20" fill="none" stroke="#5b6b85" stroke-width="3"/>'
    )
    return tile("#8798b4", "#3f4c63", glyph)


def icon_calculator():
    keys = ""
    for r in range(4):
        for c in range(4):
            x, y = 34 + c * 20, 40 + r * 18
            color = "#0fb5ae" if c == 3 else ("#8e8e93" if r == 0 else "#d1d1d6")
            keys += f'<rect x="{x - 7}" y="{y - 6}" width="14" height="12" rx="3.5" fill="{color}"/>'
    screen = '<rect x="27" y="22" width="74" height="10" rx="3" fill="#1c1c1e" opacity="0.85"/>'
    return tile("#fbfbfd", "#dcdce2", screen + keys.replace('y="34"', 'y="36"'))


def icon_camera():
    glyph = (
        '<path d="M28 50 q0-6 6-6 h12 l6-8 h24 l6 8 h12 q6 0 6 6 v34 q0 6-6 6 H34 q-6 0-6-6 Z" fill="#2c2c2e"/>'
        '<circle cx="64" cy="66" r="15" fill="#636366"/>'
        '<circle cx="64" cy="66" r="9" fill="#1c1c1e"/>'
        '<circle cx="60" cy="62" r="3" fill="#fff" opacity="0.6"/>'
    )
    return tile("#f2f2f7", "#aeaeb2", glyph)


def icon_screenshot():
    glyph = (
        '<rect x="30" y="34" width="68" height="52" rx="6" fill="none" stroke="#3a3a3c" stroke-width="4" stroke-dasharray="9 6"/>'
        '<circle cx="86" cy="80" r="14" fill="#0a84ff"/>'
        f'<path d="M86 73 V87 M79 80 H93" stroke="{W}" stroke-width="3.5" stroke-linecap="round"/>'
    )
    return tile("#ffffff", "#d1d1d6", glyph)


def icon_sideload():
    glyph = (
        '<path d="M64 30 L96 44 V82 L64 98 L32 82 V44 Z" fill="#f4d29c"/>'
        '<path d="M64 30 L96 44 L64 58 L32 44 Z" fill="#ffe7bd"/>'
        '<path d="M64 58 V98" stroke="#c99a55" stroke-width="2"/>'
        '<path d="M48 37 L80 51 V62" fill="none" stroke="#c99a55" stroke-width="4"/>'
    )
    return tile("#c08a4a", "#8a5a26", glyph)


def icon_feedback():
    glyph = (
        f'<path d="M32 42 q0-8 8-8 h48 q8 0 8 8 v28 q0 8-8 8 H56 L42 90 V78 h-2 q-8 0-8-8 Z" fill="{W}"/>'
        '<path d="M64 44 l4.4 9 9.9 1.4 -7.2 7 1.7 9.8 -8.8-4.6 -8.8 4.6 1.7-9.8 -7.2-7 9.9-1.4 Z" fill="#ff9500"/>'
    )
    return tile("#ffc24a", "#ff7a00", glyph)


APPS = {
    icon_files: ["io.elementary.files", "system-file-manager", "org.gnome.Nautilus"],
    icon_web: ["org.gnome.Epiphany", "web-browser"],
    icon_mail: ["io.elementary.mail", "internet-mail"],
    icon_tasks: ["io.elementary.tasks"],
    icon_calendar: ["io.elementary.calendar", "office-calendar"],
    icon_music: ["io.elementary.music", "multimedia-audio-player"],
    icon_videos: ["io.elementary.videos", "multimedia-video-player"],
    icon_photos: ["io.elementary.photos", "multimedia-photo-viewer"],
    icon_appcenter: ["io.elementary.appcenter", "system-software-install"],
    icon_terminal: ["io.elementary.terminal", "utilities-terminal"],
    icon_code: ["io.elementary.code", "accessories-text-editor"],
    icon_settings: ["io.elementary.settings", "io.elementary.switchboard",
                    "preferences-system", "preferences-desktop"],
    icon_calculator: ["io.elementary.calculator", "accessories-calculator"],
    icon_camera: ["io.elementary.camera", "camera-photo"],
    icon_screenshot: ["io.elementary.screenshot", "applets-screenshooter"],
    icon_sideload: ["io.elementary.sideload", "package-x-generic"],
    icon_feedback: ["io.elementary.feedback"],
}


# ------------------------------------------------------------------ carpetas

def folder(glyph=""):
    back = uid("b")
    front = uid("fr")
    shadow = uid("s")
    defs = (
        f'<linearGradient id="{back}" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#3d9cf0"/><stop offset="1" stop-color="#2a7fd8"/></linearGradient>'
        f'<linearGradient id="{front}" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#8fd3ff"/><stop offset="1" stop-color="#5ab4fa"/></linearGradient>'
        f'<filter id="{shadow}" x="-20%" y="-20%" width="140%" height="140%">'
        '<feGaussianBlur stdDeviation="2"/></filter>'
    )
    body = (
        '<path d="M12 34 q0-8 8-8 h28 q4 0 7 3 l6 6 h47 q8 0 8 8 v50 q0 8-8 8 H20 q-8 0-8-8 Z" '
        f'fill="#000" opacity="0.22" transform="translate(0 2)" filter="url(#{shadow})"/>'
        f'<path d="M12 34 q0-8 8-8 h28 q4 0 7 3 l6 6 h47 q8 0 8 8 v50 q0 8-8 8 H20 q-8 0-8-8 Z" fill="url(#{back})"/>'
        f'<path d="M12 50 q0-7 7-7 h90 q7 0 7 7 v43 q0 8-8 8 H20 q-8 0-8-8 Z" fill="url(#{front})"/>'
        '<path d="M19 44 h90" stroke="#fff" stroke-opacity="0.55" stroke-width="1.5"/>'
        + glyph
    )
    return svg(body, defs)


C = "#2f84d8"  # color del dibujo grabado en las carpetas

FOLDERS = {
    "folder": "",
    "folder-documents": f'<path d="M54 56 h14 l8 8 v22 h-22 Z" fill="none" stroke="{C}" stroke-width="3.5" stroke-linejoin="round"/>',
    "folder-download": f'<path d="M64 56 V84 M54 75 L64 85 L74 75" fill="none" stroke="{C}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>',
    "folder-music": f'<path d="M58 60 L76 56 V80" fill="none" stroke="{C}" stroke-width="3.5"/><path d="M58 60 V84" stroke="{C}" stroke-width="3.5"/><circle cx="54" cy="84" r="5" fill="{C}"/><circle cx="72" cy="80" r="5" fill="{C}"/>',
    "folder-pictures": f'<path d="M48 84 L60 68 L67 76 L72 70 L82 84 Z" fill="{C}"/><circle cx="76" cy="62" r="4" fill="{C}"/>',
    "folder-videos": f'<rect x="48" y="60" width="32" height="24" rx="4" fill="none" stroke="{C}" stroke-width="3.5"/><path d="M60 66 L70 72 L60 78 Z" fill="{C}"/>',
    "folder-templates": f'<rect x="50" y="58" width="28" height="28" rx="3" fill="none" stroke="{C}" stroke-width="3.5" stroke-dasharray="5 4"/>',
    "folder-publicshare": f'<circle cx="58" cy="64" r="5" fill="{C}"/><circle cx="72" cy="64" r="5" fill="{C}"/><path d="M48 84 q10-14 20 0 M62 84 q10-14 20 0" fill="none" stroke="{C}" stroke-width="3.5"/>',
    "folder-remote": f'<circle cx="64" cy="72" r="13" fill="none" stroke="{C}" stroke-width="3.5"/><path d="M51 72 h26 M64 59 v26" stroke="{C}" stroke-width="3"/>',
    "user-home": f'<path d="M48 72 L64 58 L80 72 M52 69 V86 H76 V69" fill="none" stroke="{C}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>',
    "user-desktop": f'<rect x="48" y="58" width="32" height="22" rx="3" fill="none" stroke="{C}" stroke-width="3.5"/><path d="M58 87 h12 M64 80 v7" stroke="{C}" stroke-width="3.5" stroke-linecap="round"/>',
}


def trash(full=False):
    body_grad = uid("t")
    defs = (
        f'<linearGradient id="{body_grad}" x1="0" y1="0" x2="1" y2="0">'
        '<stop offset="0" stop-color="#d5d5da"/><stop offset="0.5" stop-color="#f4f4f7"/>'
        '<stop offset="1" stop-color="#c2c2c8"/></linearGradient>'
    )
    paper = ""
    if full:
        paper = ('<path d="M44 30 L60 22 L70 34 L56 42 Z" fill="#fff" stroke="#c7c7cc"/>'
                 '<path d="M62 26 L80 24 L82 38 L64 40 Z" fill="#f2f2f7" stroke="#c7c7cc"/>')
    ridges = "".join(f'<path d="M{x} 46 L{x + (x - 64) * 0.08:.1f} 104" stroke="#9a9aa0" stroke-width="2" stroke-linecap="round" opacity="0.7"/>'
                     for x in (48, 56, 64, 72, 80))
    body = (
        paper +
        f'<path d="M34 40 H94 L88 108 q-1 6-7 6 H47 q-6 0-7-6 Z" fill="url(#{body_grad})" stroke="#8e8e93" stroke-width="1.5"/>'
        + ridges +
        '<rect x="30" y="34" width="68" height="9" rx="4.5" fill="#e5e5ea" stroke="#8e8e93" stroke-width="1.5"/>'
    )
    return svg(body, defs)


INDEX = """[Icon Theme]
Name=FIDELITY
Comment=Iconos de FIDELITY OS X (el resto se hereda de elementary)
Inherits=elementary,hicolor
Example=folder
Directories=apps/scalable,places/scalable

[apps/scalable]
Size=128
MinSize=8
MaxSize=512
Context=Applications
Type=Scalable

[places/scalable]
Size=128
MinSize=8
MaxSize=512
Context=Places
Type=Scalable
"""


def main():
    apps_dir = os.path.join(OUT, "apps", "scalable")
    places_dir = os.path.join(OUT, "places", "scalable")
    os.makedirs(apps_dir, exist_ok=True)
    os.makedirs(places_dir, exist_ok=True)
    count = 0
    for make, names in APPS.items():
        data = make()
        for name in names:
            with open(os.path.join(apps_dir, name + ".svg"), "w") as f:
                f.write(data)
            count += 1
    for name, glyph in FOLDERS.items():
        with open(os.path.join(places_dir, name + ".svg"), "w") as f:
            f.write(folder(glyph))
        count += 1
    for name, full in (("user-trash", False), ("user-trash-full", True)):
        with open(os.path.join(places_dir, name + ".svg"), "w") as f:
            f.write(trash(full))
        count += 1
    with open(os.path.join(OUT, "index.theme"), "w") as f:
        f.write(INDEX)
    print(f"{count} iconos en {OUT}")


if __name__ == "__main__":
    main()
