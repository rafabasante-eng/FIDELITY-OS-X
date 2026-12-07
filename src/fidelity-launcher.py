#!/usr/bin/env python3
"""Lanzadera de FIDELITY OS X: launcher a pantalla completa para elementary OS
con los gestos del panel táctil integrados.

  fidelity-launcher.py --background   arranque al iniciar sesión (oculta)
  fidelity-launcher.py                abre o cierra la Lanzadera
  fidelity-launcher.py --test         prueba segura: abre, cierra, reabre y termina a los 10 s
  fidelity-launcher.py --gestos       muestra en la terminal los gestos que detecta

Licencia MIT. Ver LICENSE.
"""
import os
import re
import subprocess
import sys
import time
import unicodedata

APP_ID = "es.fidelity.Launcher"

# ---------------------------------------------------------------- ajustes
ICON_SIZE = 96             # tamaño de los iconos
OSCURIDAD = 0.30           # velo sobre el fondo: 0 = fondo tal cual, 1 = negro
RENDERER = "gl"            # motor de dibujo: "gl", "ngl" o "cairo" (más lento, más compatible)

CARPETA = "Utilidades"     # carpeta automática con las herramientas del sistema
CARPETA_CATEGORIAS = {"System"}   # solo herramientas del sistema (Terminal, Monitor…);
                                   # tus apps normales quedan siempre a la vista
CARPETA_EXCLUIR = {"FileManager", "Settings", "WebBrowser", "PackageManager"}

PELLIZCO_MIN_DEDOS = 3     # juntar dedos (pulgar + 3) abre; separarlos cierra
RESPALDO_3_DEDOS = True    # deslizar 3 dedos hacia abajo también abre: el panel
                           # a veces pierde el pulgar y confunde así el pellizco
UMBRAL_PELLIZCO = 0.06     # cuánto hay que juntar/separar (6 %)
UMBRAL_DESLIZ = 8.0        # recorrido mínimo de un deslizamiento (bajo a propósito:
                           # los pellizcos mal leídos apenas se mueven)


def normalize(text):
    """Minúsculas y sin tildes, para que "mus" encuentre "Música"."""
    text = unicodedata.normalize("NFD", text.casefold())
    return "".join(c for c in text if unicodedata.category(c) != "Mn")


# ---------------------------------------------------------------- gestos

class GestureReader:
    """Interpreta las líneas de `libinput debug-events` y avisa de cada gesto
    terminado: pinch-in, pinch-out, swipe-up/down/left/right, con sus dedos."""

    PATTERN = re.compile(r"GESTURE_(SWIPE|PINCH|HOLD)_(BEGIN|UPDATE|END)")
    NUMBER = re.compile(r"-?\d+(?:\.\d+)?")

    def __init__(self, on_gesture):
        self.on_gesture = on_gesture
        self.kind = None
        self.fingers = 0
        self.scale = 1.0
        self.dx = self.dy = 0.0

    def feed(self, line):
        if "GESTURE_" not in line or " +" not in line:
            return
        head, tail = line.split(" +", 1)
        match = self.PATTERN.search(head)
        if not match:
            return
        kind, phase = match.groups()
        parts = tail.split(None, 2)          # tiempo, dedos, resto
        if len(parts) < 2:
            return
        try:
            fingers = int(parts[1])
        except ValueError:
            return
        rest = parts[2] if len(parts) > 2 else ""

        if phase == "BEGIN":
            self.kind, self.fingers = kind, fingers
            self.scale, self.dx, self.dy = 1.0, 0.0, 0.0
        elif phase == "UPDATE" and kind == self.kind:
            nums = [float(n) for n in self.NUMBER.findall(rest)]
            if kind == "SWIPE" and len(nums) >= 4:
                self.dx += nums[2]           # movimiento sin aceleración
                self.dy += nums[3]
            elif kind == "PINCH" and len(nums) >= 5:
                self.scale = nums[4]         # escala respecto al inicio
        elif phase == "END" and kind == self.kind:
            self.kind = None
            if "cancelled" in rest:
                return
            if kind == "PINCH":
                if self.scale < 1 - UMBRAL_PELLIZCO:
                    self.on_gesture("pinch-in", self.fingers)
                elif self.scale > 1 + UMBRAL_PELLIZCO:
                    self.on_gesture("pinch-out", self.fingers)
            elif kind == "SWIPE":
                if abs(self.dy) >= abs(self.dx) and abs(self.dy) > UMBRAL_DESLIZ:
                    self.on_gesture("swipe-down" if self.dy > 0 else "swipe-up", self.fingers)
                elif abs(self.dx) > UMBRAL_DESLIZ:
                    self.on_gesture("swipe-right" if self.dx > 0 else "swipe-left", self.fingers)


GESTURE_CMD = ["stdbuf", "-oL", "--", "libinput", "debug-events"]


def gesture_monitor():
    """Modo --gestos: imprime lo que se detecta, para comprobar el panel."""
    print("Haz gestos en el panel táctil. Ctrl + C para salir.\n")
    reader = GestureReader(lambda kind, fingers: print(f"  {kind} con {fingers} dedos", flush=True))
    try:
        proc = subprocess.Popen(GESTURE_CMD, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, text=True)
        for line in proc.stdout:
            if "ermission denied" in line:
                print("Sin permiso para leer el panel táctil: tu usuario debe estar en el "
                      "grupo 'input' (lo hace el instalador; luego reinicia).")
                break
            reader.feed(line)
    except KeyboardInterrupt:
        pass
    except FileNotFoundError:
        print("Falta 'libinput': sudo apt install libinput-tools")


# ---------------------------------------------------------------- estilos

CSS = """
window.lanzadera {
  background-color: #12131b;
  background-image: linear-gradient(160deg, #23263a, #0e0f15);
}
.lz-search {
  min-width: 320px; min-height: 36px; border-radius: 10px; border: none;
  box-shadow: none; background-color: rgba(255, 255, 255, 0.16); color: white;
}
stack, grid { background: none; }
.lz-content, .lz-folder-wrap {
  transition: opacity 170ms ease-out, transform 230ms cubic-bezier(0.2, 0.9, 0.3, 1);
}
.lz-content.lz-out { opacity: 0; transform: scale(1.08); }
.lz-content.lz-behind { opacity: 0.18; }
.lz-folder-wrap.lz-out { opacity: 0; transform: scale(0.92); }
.lz-app {
  background: none; background-image: none; border: none; box-shadow: none;
  padding: 10px 6px; border-radius: 24px;
}
.lz-app:hover, .lz-app:focus-visible { background-color: rgba(255, 255, 255, 0.10); }
.lz-app label { color: white; font-size: 13px; text-shadow: 0 1px 3px rgba(0, 0, 0, 0.7); }
.lz-empty { color: rgba(255, 255, 255, 0.6); font-size: 16px; }
.lz-folder-tile {
  border-radius: 24px; padding: 12px;
  background-color: rgba(255, 255, 255, 0.18);
}
.lz-folder {
  border-radius: 30px; padding: 22px 30px 28px 30px;
  background-color: rgba(36, 38, 52, 0.88);
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.45);
}
.lz-folder-title { color: white; font-size: 22px; font-weight: 600; }
.lz-dot {
  min-width: 9px; min-height: 9px; padding: 0; margin: 0 6px;
  border-radius: 99px; border: none; box-shadow: none; background-image: none;
  background-color: rgba(255, 255, 255, 0.28);
}
.lz-dot:hover { background-image: none; background-color: rgba(255, 255, 255, 0.5); }
.lz-dot.active, .lz-dot.active:hover { background-image: none; background-color: white; }
"""


# ---------------------------------------------------------------- launcher

def run_app(background, test=False):
    os.environ.setdefault("GSK_RENDERER", RENDERER)
    import gi
    gi.require_version("Gtk", "4.0")
    gi.require_version("Gdk", "4.0")
    gi.require_version("Pango", "1.0")
    gi.require_version("GdkPixbuf", "2.0")
    from gi.repository import Gdk, GdkPixbuf, Gio, GLib, Gtk, Pango

    def load_css(text):
        provider = Gtk.CssProvider()
        if hasattr(provider, "load_from_string"):
            provider.load_from_string(text)
        else:
            provider.load_from_data(text, -1)
        Gtk.StyleContext.add_provider_for_display(
            Gdk.Display.get_default(), provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

    def wallpaper_path():
        if os.environ.get("LZ_WALLPAPER"):
            return os.environ["LZ_WALLPAPER"]
        try:
            bg = Gio.Settings.new("org.gnome.desktop.background")
            keys = ["picture-uri"]
            try:
                iface = Gio.Settings.new("org.gnome.desktop.interface")
                if iface.get_string("color-scheme") == "prefer-dark":
                    keys.insert(0, "picture-uri-dark")
            except Exception:
                pass
            for key in keys:
                uri = bg.get_string(key)
                if uri:
                    path = Gio.File.new_for_uri(uri).get_path()
                    if path and os.path.exists(path):
                        return path
        except Exception:
            pass
        return None

    def blurred_texture(path):
        """Fondo esmerilado: la imagen se reduce a un tamaño diminuto y se vuelve
        a ampliar suavizando. Se calcula una vez, así que abrir no cuesta nada."""
        tiny = GdkPixbuf.Pixbuf.new_from_file_at_scale(path, 48, -1, True)
        w, h = tiny.get_width(), tiny.get_height()
        mid = tiny.scale_simple(w * 4, h * 4, GdkPixbuf.InterpType.BILINEAR)
        big = mid.scale_simple(w * 16, h * 16, GdkPixbuf.InterpType.BILINEAR)
        big.saturate_and_pixelate(big, 1.25, False)
        return Gdk.Texture.new_for_pixbuf(big)

    def search_text(info):
        words = [info.get_display_name() or "", info.get_name() or "",
                 info.get_executable() or ""]
        if hasattr(info, "get_keywords"):
            words += info.get_keywords() or []
        return normalize(" ".join(words))

    def categories(info):
        cats = info.get_categories() if hasattr(info, "get_categories") else None
        return set(filter(None, (cats or "").split(";")))

    def clear(container):
        child = container.get_first_child()
        while child is not None:
            nxt = child.get_next_sibling()
            container.remove(child)
            child = nxt

    class Folder:
        def __init__(self, name, infos):
            self.name = name
            self.infos = infos

    class Lanzadera(Gtk.Application):
        def __init__(self):
            # La prueba usa otro nombre para no chocar con la copia residente.
            super().__init__(application_id=APP_ID + ".Test" if test else APP_ID)
            self.background = background
            self.win = None
            self.apps = []          # [(info, texto de búsqueda)]
            self.items = []         # lo que se ve en las páginas: apps y carpeta
            self.layout = None      # (columnas, filas)
            self.pages = 1
            self.page = 0
            self.query = ""
            self.matches = []
            self.folder_open = False
            self.shown_at = 0.0
            self.scroll_acc = 0.0
            self.scroll_lock = False
            self.icons = {}         # iconos ya dibujados, fijos en memoria
            self.scale = 1
            self.gesture_retries = 0

        # ------------------------------------------------ arranque

        def do_startup(self):
            Gtk.Application.do_startup(self)
            self.hold()  # sigue viva aunque la ventana esté oculta
            load_css(CSS)
            load_css(f".lz-dim {{ background-color: rgba(0, 0, 0, {OSCURIDAD}); }}")
            self.build()
            self.load_wallpaper()
            try:  # si cambias el fondo de pantalla, la Lanzadera lo sigue
                self.bg_settings = Gio.Settings.new("org.gnome.desktop.background")
                self.bg_settings.connect("changed", lambda *_: self.load_wallpaper())
            except Exception:
                self.bg_settings = None
            self.monitor = Gio.AppInfoMonitor.get()
            self.monitor.connect("changed", lambda *_: self.reload_apps())
            self.reload_apps()
            if not test:
                self.reader = GestureReader(self.on_gesture)
                self.start_gestures()

        def build(self):
            # El contenido se crea una vez y se queda cargado; la ventana se crea
            # nueva en cada apertura (reabrir la misma la dejaba en negro).
            box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=24)
            box.add_css_class("lz-content")
            box.set_margin_top(40)
            box.set_margin_bottom(28)
            box.set_margin_start(72)
            box.set_margin_end(72)

            self.search = Gtk.SearchEntry(placeholder_text="Buscar")
            self.search.add_css_class("lz-search")
            self.search.set_halign(Gtk.Align.CENTER)
            if hasattr(self.search, "set_search_delay"):
                self.search.set_search_delay(60)
            self.search.connect("search-changed", self.on_search)
            self.search.connect("activate", self.on_enter)
            box.append(self.search)

            self.stack = Gtk.Stack(vexpand=True, hexpand=True, transition_duration=320,
                                   hhomogeneous=False, vhomogeneous=False)
            box.append(self.stack)
            self.results = Gtk.Box(hexpand=True)
            self.stack.add_named(self.results, "results")

            self.dots = Gtk.Box(halign=Gtk.Align.CENTER)
            self.dot_buttons = []
            box.append(self.dots)
            self.box = box

            # Carpeta abierta: panel flotante en el centro.
            self.folder_wrap = Gtk.Box(halign=Gtk.Align.CENTER, valign=Gtk.Align.CENTER)
            self.folder_wrap.add_css_class("lz-folder-wrap")
            self.folder_wrap.set_visible(False)
            panel = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=18)
            panel.add_css_class("lz-folder")
            self.folder_title = Gtk.Label()
            self.folder_title.add_css_class("lz-folder-title")
            self.folder_grid_holder = Gtk.Box()
            panel.append(self.folder_title)
            panel.append(self.folder_grid_holder)
            self.folder_wrap.append(panel)
            self.folder_panel = panel

            # Capas: fondo esmerilado, velo oscuro, iconos y carpeta abierta.
            self.wallpaper = Gtk.Picture(can_shrink=True, can_target=False)
            if hasattr(Gtk, "ContentFit"):
                self.wallpaper.set_content_fit(Gtk.ContentFit.COVER)
            veil = Gtk.Box(can_target=False)
            veil.add_css_class("lz-dim")
            self.root = Gtk.Overlay()
            self.root.set_child(self.wallpaper)
            self.root.add_overlay(veil)
            self.root.add_overlay(box)
            self.root.add_overlay(self.folder_wrap)

        def load_wallpaper(self):
            path = wallpaper_path()
            texture = None
            if path:
                try:
                    texture = blurred_texture(path)
                except Exception as err:
                    print(f"No se pudo cargar el fondo: {err}", file=sys.stderr)
            self.wallpaper.set_paintable(texture)  # sin fondo: degradado oscuro

        # ------------------------------------------------ gestos

        def start_gestures(self):
            try:
                self.gproc = Gio.Subprocess.new(
                    GESTURE_CMD,
                    Gio.SubprocessFlags.STDOUT_PIPE | Gio.SubprocessFlags.STDERR_MERGE)
            except GLib.Error as err:
                print(f"Gestos desactivados: {err.message}", file=sys.stderr)
                return
            self.gstream = Gio.DataInputStream.new(self.gproc.get_stdout_pipe())
            self.gstream.read_line_async(GLib.PRIORITY_DEFAULT, None, self.on_gesture_line)
            self.gproc.wait_async(None, self.on_gestures_exit)

        def on_gesture_line(self, stream, result):
            try:
                line, _length = stream.read_line_finish_utf8(result)
            except GLib.Error:
                line = None
            if line is None:
                return
            if "ermission denied" in line and self.gesture_retries == 0:
                print("Gestos: sin permiso para leer el panel táctil. Tu usuario debe "
                      "estar en el grupo 'input' y hay que reiniciar.", file=sys.stderr)
            self.reader.feed(line)
            stream.read_line_async(GLib.PRIORITY_DEFAULT, None, self.on_gesture_line)

        def on_gestures_exit(self, proc, result):
            try:
                proc.wait_finish(result)
            except GLib.Error:
                pass
            self.gesture_retries += 1
            if self.gesture_retries <= 5:  # p. ej. tras suspender el equipo
                GLib.timeout_add_seconds(5, lambda: self.start_gestures() or False)

        def on_gesture(self, kind, fingers):
            if kind == "pinch-in" and fingers >= PELLIZCO_MIN_DEDOS:
                if not self.visible():
                    self.show()
            elif kind == "pinch-out" and fingers >= PELLIZCO_MIN_DEDOS:
                if self.visible():
                    self.hide()
            elif (kind == "swipe-down" and fingers == 3 and RESPALDO_3_DEDOS
                    and not self.visible()):
                self.show()

        # ------------------------------------------------ apps, iconos y páginas

        def compute_layout(self):
            w, h = 1536, 960
            monitors = Gdk.Display.get_default().get_monitors()
            if monitors.get_n_items():
                monitor = monitors.get_item(0)
                geo = monitor.get_geometry()
                w, h = geo.width, geo.height
                scale = monitor.get_scale_factor()
                if scale != self.scale:
                    self.scale = scale
                    self.icons = {}
                    self.layout = None
            cols = 7 if w >= 1300 else 6
            rows = max(3, min(5, (h - 170) // 160))
            return cols, rows, w, h

        def reload_apps(self):
            apps = [a for a in Gio.AppInfo.get_all() if a.should_show()]
            apps.sort(key=lambda a: normalize(a.get_display_name() or ""))
            self.apps = [(a, search_text(a)) for a in apps]

            tools = [a for a in apps
                     if categories(a) & CARPETA_CATEGORIAS
                     and not categories(a) & CARPETA_EXCLUIR]
            if len(tools) >= 3:
                items = [a for a in apps if a not in tools] + [Folder(CARPETA, tools)]
            else:
                items = list(apps)
            items.sort(key=lambda i: normalize(
                i.name if isinstance(i, Folder) else (i.get_display_name() or "")))
            self.items = items
            self.build_pages(force=True)

        def icon_for(self, info, size=ICON_SIZE):
            """Carga y dibuja el icono una sola vez y lo guarda: así no hay que
            recargarlo tras un rato sin usar la Lanzadera."""
            key = (info.get_id() or info.get_name(), size)
            if key in self.icons:
                return self.icons[key]
            paintable = None
            try:
                icon = info.get_icon() or Gio.ThemedIcon.new("application-x-executable")
                theme = Gtk.IconTheme.get_for_display(Gdk.Display.get_default())
                paintable = theme.lookup_by_gicon(icon, size, self.scale,
                                                  Gtk.TextDirection.NONE,
                                                  Gtk.IconLookupFlags(0))
                snap = Gtk.Snapshot()  # dibujo "en vacío" para precargarlo
                paintable.snapshot(snap, size, size)
                snap.to_node()
            except Exception:
                paintable = None
            self.icons[key] = paintable
            return paintable

        def image_for(self, info, size):
            paintable = self.icon_for(info, size)
            if paintable is not None:
                img = Gtk.Image.new_from_paintable(paintable)
            else:
                icon = info.get_icon()
                img = (Gtk.Image.new_from_gicon(icon) if icon
                       else Gtk.Image.new_from_icon_name("application-x-executable"))
            img.set_pixel_size(size)
            return img

        def make_tile(self, picture, name, on_click):
            btn = Gtk.Button(tooltip_text=name)
            btn.add_css_class("lz-app")
            box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
            lbl = Gtk.Label(label=name, ellipsize=Pango.EllipsizeMode.END,
                            max_width_chars=16, justify=Gtk.Justification.CENTER)
            box.append(picture)
            box.append(lbl)
            btn.set_child(box)
            btn.connect("clicked", lambda *_: on_click())
            return btn

        def make_app_button(self, info):
            name = info.get_display_name() or info.get_name() or ""
            return self.make_tile(self.image_for(info, ICON_SIZE), name,
                                  lambda: self.launch(info))

        def make_folder_button(self, folder):
            mini = int(ICON_SIZE * 0.22)
            grid = Gtk.Grid(column_spacing=4, row_spacing=4,
                            halign=Gtk.Align.CENTER, valign=Gtk.Align.CENTER)
            for i, info in enumerate(folder.infos[:9]):
                grid.attach(self.image_for(info, mini), i % 3, i // 3, 1, 1)
            tile = Gtk.Box()
            tile.add_css_class("lz-folder-tile")
            tile.set_size_request(ICON_SIZE, ICON_SIZE)
            tile.set_halign(Gtk.Align.CENTER)
            grid.set_hexpand(True)
            tile.append(grid)
            return self.make_tile(tile, folder.name, lambda: self.open_folder(folder))

        def make_grid(self, items, cols=None, rows=None, fill=True):
            if cols is None:
                cols, rows = self.layout
            grid = Gtk.Grid(column_homogeneous=True, row_homogeneous=True,
                            column_spacing=8, row_spacing=14, hexpand=True,
                            valign=Gtk.Align.CENTER)
            for i, item in enumerate(items):
                widget = (self.make_folder_button(item) if isinstance(item, Folder)
                          else self.make_app_button(item))
                grid.attach(widget, i % cols, i // cols, 1, 1)
            if fill:
                # Huecos invisibles en las casillas vacías: todas las páginas
                # miden lo mismo y los iconos no se estiran ni saltan de sitio.
                for i in range(len(items), cols * rows):
                    filler = Gtk.Box()
                    filler.set_size_request(1, ICON_SIZE + 60)
                    grid.attach(filler, i % cols, i // cols, 1, 1)
            return grid

        def build_pages(self, force=False):
            cols, rows, _w, _h = self.compute_layout()
            if not force and self.layout == (cols, rows):
                return
            self.layout = (cols, rows)
            for n in range(self.pages + 1):
                old = self.stack.get_child_by_name(f"p{n}")
                if old is not None:
                    self.stack.remove(old)
            per = cols * rows
            chunks = [self.items[i:i + per] for i in range(0, len(self.items), per)] or [[]]
            for n, chunk in enumerate(chunks):
                self.stack.add_named(self.make_grid(chunk), f"p{n}")
            self.pages = len(chunks)

            clear(self.dots)
            self.dot_buttons = []
            for n in range(self.pages):
                dot = Gtk.Button(valign=Gtk.Align.CENTER)
                dot.add_css_class("lz-dot")
                dot.connect("clicked", lambda _b, n=n: self.go(n))
                self.dots.append(dot)
                self.dot_buttons.append(dot)
            self.dots.set_visible(self.pages > 1 and not self.query)
            self.go(min(self.page, self.pages - 1), animate=False)

        def go(self, n, animate=True):
            n = max(0, min(self.pages - 1, n))
            if not animate or n == self.page:
                transition = Gtk.StackTransitionType.NONE
            elif n > self.page:
                transition = Gtk.StackTransitionType.SLIDE_LEFT
            else:
                transition = Gtk.StackTransitionType.SLIDE_RIGHT
            self.page = n
            if not self.query:
                self.stack.set_visible_child_full(f"p{n}", transition)
            for i, dot in enumerate(self.dot_buttons):
                if i == n:
                    dot.add_css_class("active")
                else:
                    dot.remove_css_class("active")

        # ------------------------------------------------ carpeta

        def open_folder(self, folder):
            self.folder_title.set_label(folder.name)
            clear(self.folder_grid_holder)
            cols = min(5, max(3, len(folder.infos)))
            rows = (len(folder.infos) + cols - 1) // cols
            self.folder_grid_holder.append(
                self.make_grid(folder.infos, cols, rows, fill=False))
            self.folder_wrap.add_css_class("lz-out")
            self.folder_wrap.set_visible(True)
            self.folder_open = True
            self.box.add_css_class("lz-behind")  # el resto se apaga, como en el Mac
            GLib.timeout_add(16, lambda: self.folder_wrap.remove_css_class("lz-out") or False)

        def close_folder(self):
            if not self.folder_open:
                return
            self.folder_open = False
            self.folder_wrap.add_css_class("lz-out")
            self.box.remove_css_class("lz-behind")

            def done():
                if not self.folder_open:
                    self.folder_wrap.set_visible(False)
                return False
            GLib.timeout_add(180, done)

        # ------------------------------------------------ búsqueda

        def on_search(self, entry):
            self.query = normalize(entry.get_text().strip())
            fade = Gtk.StackTransitionType.CROSSFADE
            if not self.query:
                self.matches = []
                self.stack.set_visible_child_full(f"p{self.page}", fade)
                self.dots.set_visible(self.pages > 1)
                return
            self.close_folder()
            self.matches = [info for info, hay in self.apps if self.query in hay]
            cols, rows = self.layout
            clear(self.results)
            if self.matches:
                self.results.append(self.make_grid(self.matches[:cols * rows]))
            else:
                empty = Gtk.Label(label="Sin resultados", hexpand=True)
                empty.add_css_class("lz-empty")
                self.results.append(empty)
            self.stack.set_visible_child_full("results", fade)
            self.dots.set_visible(False)

        def on_enter(self, _entry):
            if self.matches:
                self.launch(self.matches[0])

        # ------------------------------------------------ teclado, ratón y panel

        def on_key(self, _ctrl, keyval, _code, _state):
            if keyval == Gdk.KEY_Escape:
                if self.folder_open:
                    self.close_folder()
                elif self.query:  # como en el Mac: primero borra la búsqueda
                    self.search.set_text("")
                else:
                    self.hide()
                return True
            if not self.query and not self.folder_open:
                if keyval in (Gdk.KEY_Right, Gdk.KEY_Page_Down):
                    self.go(self.page + 1)
                    return True
                if keyval in (Gdk.KEY_Left, Gdk.KEY_Page_Up):
                    self.go(self.page - 1)
                    return True
            return False

        def on_background_click(self, _gesture, _n, x, y):
            if self.folder_open:
                # Un clic dentro del panel de la carpeta (fuera de un icono) no cierra nada.
                target = self.win.pick(x, y, Gtk.PickFlags.DEFAULT) if self.win else None
                if target is not None and (target is self.folder_panel
                                           or target.is_ancestor(self.folder_panel)):
                    return
                self.close_folder()
            else:
                self.hide()

        def on_scroll(self, ctrl, dx, dy):
            if self.query or self.folder_open:
                return False
            if ctrl.get_unit() == Gdk.ScrollUnit.WHEEL:  # rueda del ratón
                step = dx if abs(dx) > abs(dy) else dy
                if step:
                    self.go(self.page + (1 if step > 0 else -1))
                return True
            # Panel táctil: deslizar con dos dedos pasa una página por gesto.
            if self.scroll_lock:
                return True
            self.scroll_acc += dx
            if abs(self.scroll_acc) > 40:
                self.go(self.page + (1 if self.scroll_acc > 0 else -1))
                self.scroll_lock = True
            return True

        def on_scroll_reset(self, *_):
            self.scroll_acc = 0.0
            self.scroll_lock = False

        # ------------------------------------------------ ventana

        def make_window(self):
            win = Gtk.ApplicationWindow(application=self)
            win.set_decorated(False)
            win.add_css_class("lanzadera")
            win.connect("close-request", lambda *_: self.hide() or True)

            keys = Gtk.EventControllerKey()
            keys.set_propagation_phase(Gtk.PropagationPhase.CAPTURE)
            keys.connect("key-pressed", self.on_key)
            win.add_controller(keys)

            scroll = Gtk.EventControllerScroll(
                flags=Gtk.EventControllerScrollFlags.BOTH_AXES)
            scroll.connect("scroll", self.on_scroll)
            scroll.connect("scroll-begin", self.on_scroll_reset)
            scroll.connect("scroll-end", self.on_scroll_reset)
            win.add_controller(scroll)

            click = Gtk.GestureClick()  # clic en el fondo vacío: cierra
            click.connect("released", self.on_background_click)
            win.add_controller(click)

            win.connect("notify::is-active", self.on_active)  # cambiar de ventana: cierra

            _c, _r, w, h = self.compute_layout()
            win.set_default_size(w, h)
            old = self.root.get_parent()
            if old is not None:
                old.set_child(None)
            win.set_child(self.root)
            self.search.set_key_capture_widget(win)
            return win

        def visible(self):
            return self.win is not None and self.win.get_visible()

        def on_active(self, win, _pspec):
            # Margen de medio segundo para las animaciones del sistema.
            if (win is self.win and win.get_visible() and not win.is_active()
                    and time.monotonic() - self.shown_at > 0.5):
                self.hide()

        def watchdog(self, win):
            # Seguridad: si se ve pero no recibe el teclado, se quita sola
            # para no dejar nunca una ventana bloqueando la pantalla.
            if win is self.win and win.get_visible() and not win.is_active():
                self.hide(animate=False)
            return False

        def launch(self, info):
            ctx = Gdk.Display.get_default().get_app_launch_context()
            try:
                info.launch([], ctx)
            except GLib.Error as err:
                print(err.message, file=sys.stderr)
            self.hide()

        def show(self):
            self.hide(animate=False)
            self.build_pages()  # se rehace solo si cambió la pantalla
            self.query = ""
            self.matches = []
            self.search.set_text("")
            self.folder_open = False
            self.folder_wrap.set_visible(False)
            self.box.remove_css_class("lz-behind")
            self.go(0, animate=False)
            self.stack.set_visible_child_full("p0", Gtk.StackTransitionType.NONE)
            self.dots.set_visible(self.pages > 1)
            self.on_scroll_reset()
            self.box.add_css_class("lz-out")  # empieza transparente y algo ampliada
            self.win = self.make_window()
            self.shown_at = time.monotonic()
            self.win.fullscreen()
            self.win.present()
            self.search.grab_focus()
            win = self.win

            def reveal():  # zoom suave hacia su sitio, como en el Mac
                if win is self.win:
                    self.box.remove_css_class("lz-out")
                    self.search.grab_focus()
                return False
            GLib.timeout_add(30, reveal)
            GLib.timeout_add(1500, self.watchdog, self.win)
            if os.environ.get("LZ_DEBUG"):
                clock = self.win.get_frame_clock()
                if clock is not None:
                    start = self.shown_at

                    def painted(c, *_):
                        print(f"abierta en {(time.monotonic() - start) * 1000:.0f} ms",
                              file=sys.stderr, flush=True)
                        c.disconnect(handler[0])
                    handler = [clock.connect("after-paint", painted)]

        def hide(self, animate=True):
            win, self.win = self.win, None
            if win is None:
                return
            self.search.set_key_capture_widget(None)
            if animate:
                self.box.add_css_class("lz-out")
                self.folder_wrap.add_css_class("lz-out")
                GLib.timeout_add(170, self.dispose, win)
            else:
                self.dispose(win)

        def dispose(self, win):
            win.set_visible(False)
            if self.root.get_parent() is win:
                win.set_child(None)  # el contenido se conserva para la próxima vez
            win.destroy()
            return False

        def do_activate(self):
            if test:
                # Prueba completa: abre, cierra, vuelve a abrir y termina sola.
                self.show()
                GLib.timeout_add(3000, lambda: self.hide() or False)
                GLib.timeout_add(4500, lambda: self.show() or False)
                GLib.timeout_add_seconds(10, lambda: self.quit() or False)
                return
            if self.background:  # arranque al iniciar sesión: quedarse oculta
                self.background = False
                return
            if self.visible():
                self.hide()
            else:
                self.show()

    return Lanzadera().run([sys.argv[0]])


if __name__ == "__main__":
    if "--gestos" in sys.argv:
        gesture_monitor()
    elif "--test" in sys.argv:
        sys.exit(run_app(False, test=True))
    else:
        sys.exit(run_app("--background" in sys.argv))
