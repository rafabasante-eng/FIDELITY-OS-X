#!/usr/bin/env python3
"""Genera el tema de cursor FIDELITY-cursors (diseño original).

Dibuja cada cursor en SVG, lo rasteriza con rsvg-convert a varios tamaños y
escribe los archivos en formato Xcursor sin herramientas externas.
Los cursores que no se definen aquí se heredan del tema de elementary.

Uso: python3 make_cursors.py <carpeta_salida>
Licencia MIT.
"""
import os
import struct
import subprocess
import sys
import tempfile

import gi
gi.require_version("GdkPixbuf", "2.0")
from gi.repository import GdkPixbuf  # noqa: E402

OUT = sys.argv[1] if len(sys.argv) > 1 else "FIDELITY-cursors"
SIZES = (24, 32, 48, 64)
BOX = 32  # los dibujos se hacen en una cuadrícula de 32 x 32

SHADOW = ('<filter id="s" x="-30%" y="-30%" width="160%" height="160%">'
          '<feGaussianBlur stdDeviation="0.9"/></filter>')


def svg(body, shadow_of=None):
    shadow = ""
    if shadow_of:
        shadow = f'<g transform="translate(0.6 1.2)" opacity="0.35" filter="url(#s)">{shadow_of}</g>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{BOX}" height="{BOX}" '
            f'viewBox="0 0 {BOX} {BOX}"><defs>{SHADOW}</defs>{shadow}{body}</svg>')


def outlined(path, fill="#1c1c1e", line="#ffffff", width=1.6, transform=""):
    t = f' transform="{transform}"' if transform else ""
    body = (f'<path d="{path}"{t} fill="{fill}" stroke="{line}" stroke-width="{width}" '
            'stroke-linejoin="round" paint-order="stroke"/>')
    shadow = f'<path d="{path}"{t} fill="#000" stroke="#000" stroke-width="{width}" stroke-linejoin="round"/>'
    return svg(body, shadow)


ARROW = "M6 3 L6 25 L11.2 20.3 L14.6 28 L18 26.5 L14.7 19 L21.5 19 Z"
DOUBLE = "M16 4 L22 10 L18.5 10 L18.5 22 L22 22 L16 28 L10 22 L13.5 22 L13.5 10 L10 10 Z"
IBEAM = ("M11 5 H14 Q16 5 16 7 Q16 5 18 5 H21 V7.5 H18.5 Q17.3 7.5 17.3 9 V23 Q17.3 24.5 18.5 24.5 "
         "H21 V27 H18 Q16 27 16 25 Q16 27 14 27 H11 V24.5 H13.5 Q14.7 24.5 14.7 23 V9 "
         "Q14.7 7.5 13.5 7.5 H11 Z")
CROSS = "M15 5 H17 V15 H27 V17 H17 V27 H15 V17 H5 V15 H15 Z"
MOVE = ("M16 3 L21 8 L17.3 8 L17.3 14.7 L24 14.7 L24 11 L29 16 L24 21 L24 17.3 L17.3 17.3 "
        "L17.3 24 L21 24 L16 29 L11 24 L14.7 24 L14.7 17.3 L8 17.3 L8 21 L3 16 L8 11 L8 14.7 "
        "L14.7 14.7 L14.7 8 L11 8 Z")
HAND = ("M12.5 15 V6.5 Q12.5 4.5 14.3 4.5 Q16 4.5 16 6.5 V13 Q16 11.4 17.7 11.4 Q19.4 11.4 19.4 13 "
        "V14 Q19.4 12.5 21 12.5 Q22.6 12.5 22.6 14.2 V15.2 Q22.6 13.8 24.1 13.8 Q25.7 13.8 25.7 15.6 "
        "V21 Q25.7 27.5 19.5 27.5 H17 Q13.5 27.5 11.6 24.6 L7.4 18.4 Q6.5 17 7.7 16.1 "
        "Q8.9 15.3 10 16.4 Z")
OPEN_HAND = ("M10 17 V9.5 Q10 8 11.5 8 Q13 8 13 9.5 V15 V7 Q13 5.5 14.5 5.5 Q16 5.5 16 7 V15 V7.6 "
             "Q16 6.1 17.5 6.1 Q19 6.1 19 7.6 V15.5 V10 Q19 8.5 20.5 8.5 Q22 8.5 22 10 V20 "
             "Q22 27 15.5 27 Q11.8 27 9.8 23.6 L6.6 18.4 Q5.9 17.2 7 16.5 Q8.2 15.8 9.1 16.8 Z")
FIST = ("M9 14.5 Q9 12.8 10.6 12.8 Q12 12.8 12.2 14 Q12.4 12 14.2 12 Q16 12 16.1 13.6 "
        "Q16.4 12 18.2 12 Q20 12 20.1 13.8 Q20.6 12.6 22 12.8 Q23.6 13 23.6 14.8 V20 "
        "Q23.6 27 17 27 Q11.5 27 10 22.5 Q9 19.5 9 17 Z")


def not_allowed():
    body = ('<circle cx="16" cy="16" r="10.5" fill="none" stroke="#ffffff" stroke-width="6"/>'
            '<circle cx="16" cy="16" r="10.5" fill="none" stroke="#ff3b30" stroke-width="3"/>'
            '<path d="M8.6 23.4 L23.4 8.6" stroke="#ffffff" stroke-width="6" stroke-linecap="round"/>'
            '<path d="M8.6 23.4 L23.4 8.6" stroke="#ff3b30" stroke-width="3" stroke-linecap="round"/>')
    return svg(body, '<circle cx="16" cy="16" r="10.5" fill="none" stroke="#000" stroke-width="6"/>')


def help_cursor():
    arrow = (f'<path d="{ARROW}" fill="#1c1c1e" stroke="#fff" stroke-width="1.6" '
             'stroke-linejoin="round" paint-order="stroke"/>')
    bubble = ('<circle cx="24" cy="24" r="6.5" fill="#0a84ff" stroke="#fff" stroke-width="1.4"/>'
              '<path d="M21.8 22.4 Q21.8 20.3 24 20.3 Q26.2 20.3 26.2 22.2 Q26.2 23.5 24.6 24.2 '
              'Q24 24.5 24 25.3" fill="none" stroke="#fff" stroke-width="1.6" stroke-linecap="round"/>'
              '<circle cx="24" cy="27.5" r="0.9" fill="#fff"/>')
    return svg(arrow + bubble, f'<path d="{ARROW}" fill="#000"/>')


def spinner(frame, frames, with_arrow):
    """Anillo azul que gira (12 fotogramas)."""
    cx, cy, r = (22, 22, 6) if with_arrow else (16, 16, 9)
    width = 2.6 if with_arrow else 3.6
    angle = 360 * frame / frames
    ring = (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#fff" stroke-width="{width + 2.6}"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#d1d1d6" stroke-width="{width}"/>'
            f'<path d="M{cx} {cy - r} A{r} {r} 0 0 1 {cx + r} {cy}" fill="none" stroke="#0a84ff" '
            f'stroke-width="{width}" stroke-linecap="round" transform="rotate({angle} {cx} {cy})"/>')
    arrow = ""
    if with_arrow:
        arrow = (f'<path d="{ARROW}" fill="#1c1c1e" stroke="#fff" stroke-width="1.6" '
                 'stroke-linejoin="round" paint-order="stroke"/>')
    return svg(arrow + ring, f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#000" stroke-width="{width + 2.6}"/>')


# nombre principal: (svg o lista de svg, punto activo en la cuadrícula de 32, alias)
CURSORS = {
    "default": (outlined(ARROW), (6, 3),
                ["left_ptr", "arrow", "top_left_arrow", "context-menu", "copy", "alias",
                 "dnd-none", "dnd-copy", "dnd-link", "dnd-move", "dnd-ask"]),
    "pointer": (outlined(HAND, fill="#ffffff", line="#1c1c1e", width=1.4), (14.3, 4.5),
                ["hand", "hand1", "hand2", "pointing_hand",
                 "e29285e634086352946a0e7090d73106", "9d800788f1b08800ae810202380a0822"]),
    "text": (outlined(IBEAM), (16, 16), ["xterm", "ibeam", "vertical-text"]),
    "crosshair": (outlined(CROSS), (16, 16), ["cross", "tcross", "cross_reverse", "cell"]),
    "move": (outlined(MOVE), (16, 16), ["fleur", "all-scroll", "size_all",
                                         "4498f0e0c1937ffe01fd06f973665830",
                                         "9081237383d90e509aa00f00170e968f"]),
    "not-allowed": (not_allowed(), (16, 16), ["crossed_circle", "no-drop", "forbidden",
                                              "circle", "03b6e0fcb3499374a867c041f52298f0"]),
    "help": (help_cursor(), (6, 3), ["question_arrow", "whats_this", "left_ptr_help",
                                     "5c6cd98b3f3ebcb1f9c7f1c204630408",
                                     "d9ce0ab605698f320427677b458ad60b"]),
    "grab": (outlined(OPEN_HAND, fill="#ffffff", line="#1c1c1e", width=1.4), (15, 14),
             ["openhand", "5aca4d189052212118709018842178c0"]),
    "grabbing": (outlined(FIST, fill="#ffffff", line="#1c1c1e", width=1.4), (16, 17),
                 ["closedhand", "dragging", "208530c400c041818281048008011002"]),
    "ns-resize": (outlined(DOUBLE), (16, 16),
                  ["n-resize", "s-resize", "row-resize", "sb_v_double_arrow", "v_double_arrow",
                   "size_ver", "top_side", "bottom_side", "split_v",
                   "00008160000006810000408080010102", "2870a09082c103050810ffdffffe0204"]),
    "ew-resize": (outlined(DOUBLE, transform="rotate(90 16 16)"), (16, 16),
                  ["e-resize", "w-resize", "col-resize", "sb_h_double_arrow", "h_double_arrow",
                   "size_hor", "left_side", "right_side", "split_h",
                   "028006030e0e7ebffc7f7070c0600140", "14fef782d02440884392942c11205230"]),
    "nwse-resize": (outlined(DOUBLE, transform="rotate(-45 16 16)"), (16, 16),
                    ["nw-resize", "se-resize", "size_fdiag", "bd_double_arrow",
                     "top_left_corner", "bottom_right_corner",
                     "c7088f0f3e6c8088236ef8e1e3e70000"]),
    "nesw-resize": (outlined(DOUBLE, transform="rotate(45 16 16)"), (16, 16),
                    ["ne-resize", "sw-resize", "size_bdiag", "fd_double_arrow",
                     "top_right_corner", "bottom_left_corner",
                     "fcf1c3c7cd4491d801f1e1c78f100000"]),
    "wait": ([spinner(i, 12, False) for i in range(12)], (16, 16), ["watch"]),
    "progress": ([spinner(i, 12, True) for i in range(12)], (6, 3),
                 ["left_ptr_watch", "half-busy", "08e8e1c95fe2fc01f976f1e063a24ccd",
                  "3ecb610c1bf2410f44200f48c40d3599"]),
}


def rasterize(svg_text, size, tmp):
    src = os.path.join(tmp, "c.svg")
    png = os.path.join(tmp, "c.png")
    with open(src, "w") as f:
        f.write(svg_text)
    subprocess.run(["rsvg-convert", "-w", str(size), "-h", str(size), src, "-o", png], check=True)
    pix = GdkPixbuf.Pixbuf.new_from_file(png)
    if not pix.get_has_alpha():
        pix = pix.add_alpha(False, 0, 0, 0)
    w, h, stride = pix.get_width(), pix.get_height(), pix.get_rowstride()
    data = pix.get_pixels()
    out = bytearray()
    for y in range(h):
        row = y * stride
        for x in range(w):
            r, g, b, a = data[row + x * 4: row + x * 4 + 4]
            # Xcursor usa ARGB premultiplicado, en little-endian
            out += struct.pack("<I", (a << 24) | ((r * a // 255) << 16)
                               | ((g * a // 255) << 8) | (b * a // 255))
    return w, h, bytes(out)


def write_xcursor(path, images):
    """images: [(tamaño nominal, ancho, alto, xhot, yhot, retardo, píxeles)]"""
    ntoc = len(images)
    header = struct.pack("<4sIII", b"Xcur", 16, 0x10000, ntoc)
    position = 16 + ntoc * 12
    toc = b""
    chunks = b""
    for nominal, w, h, xhot, yhot, delay, pixels in images:
        toc += struct.pack("<III", 0xFFFD0002, nominal, position)
        chunk = struct.pack("<IIIIIIIII", 36, 0xFFFD0002, nominal, 1, w, h, xhot, yhot, delay) + pixels
        chunks += chunk
        position += len(chunk)
    with open(path, "wb") as f:
        f.write(header + toc + chunks)


def main():
    cursors_dir = os.path.join(OUT, "cursors")
    os.makedirs(cursors_dir, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        for name, (art, (hx, hy), aliases) in CURSORS.items():
            frames = art if isinstance(art, list) else [art]
            delay = 60 if len(frames) > 1 else 0
            images = []
            for size in SIZES:
                k = size / BOX
                for frame in frames:
                    w, h, px = rasterize(frame, size, tmp)
                    images.append((size, w, h, min(w - 1, round(hx * k)),
                                   min(h - 1, round(hy * k)), delay, px))
            write_xcursor(os.path.join(cursors_dir, name), images)
            for alias in aliases:
                link = os.path.join(cursors_dir, alias)
                if os.path.lexists(link):
                    os.remove(link)
                os.symlink(name, link)
    with open(os.path.join(OUT, "index.theme"), "w") as f:
        f.write("[Icon Theme]\nName=FIDELITY-cursors\n"
                "Comment=Cursor de FIDELITY OS X\nInherits=elementary,Adwaita\n")
    print(f"{len(CURSORS)} cursores en {OUT}")


if __name__ == "__main__":
    main()
