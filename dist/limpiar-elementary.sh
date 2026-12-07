#!/bin/bash
# =====================================================================
#  limpiar-elementary.sh — Deja elementary OS como recién instalado,
#  quitando todo lo que se añadió para parecerse a macOS:
#
#   · Tema WhiteSur (ventanas, iconos y cursor), en tu usuario y en el sistema
#   · Pantheon Tweaks
#   · libinput-gestures y su configuración
#   · Lanzadera (todas sus versiones) y LinxPad
#   · FIDELITY OS X, si ya estaba instalado (también el menú del logo)
#   · Ajustes cambiados: tema, iconos, cursor, fuente, botones de ventana,
#     pantalla completa y fondo de pantalla (si era uno de estos temas)
#
#  No toca tus documentos, fotos ni descargas.
#
#  Uso (como tu usuario normal, no como root):
#      bash limpiar-elementary.sh
# =====================================================================

set -u
paso()  { echo; echo "==> $1"; }
hecho() { echo "   - $1"; }

if [ "$(id -u)" -eq 0 ]; then
    echo "Ejecútalo como tu usuario normal, no como root:  bash $(basename "$0")"
    exit 1
fi

echo "Esto quitará WhiteSur, Pantheon Tweaks, libinput-gestures, la Lanzadera,"
echo "LinxPad y FIDELITY OS X, y devolverá la apariencia de elementary a la"
echo "original. Tus archivos personales no se tocan."
echo
read -r -p "¿Continuar? [s/N] " respuesta
case "$respuesta" in s|S|si|sí|SI|Sí) ;; *) echo "Cancelado."; exit 0 ;; esac

paso "Pidiendo permisos de administrador (tu contraseña)"
sudo -v || exit 1

borrar() {  # borra rutas de tu usuario si existen y lo cuenta
    for ruta in "$@"; do
        if [ -e "$ruta" ] || [ -L "$ruta" ]; then
            rm -rf "$ruta" && hecho "$ruta"
        fi
    done
}

borrar_sistema() {  # lo mismo para rutas del sistema (con sudo)
    for ruta in "$@"; do
        if [ -e "$ruta" ] || [ -L "$ruta" ]; then
            sudo rm -rf "$ruta" && hecho "$ruta"
        fi
    done
}

# ------------------------------------------------------------------ procesos
paso "Parando la Lanzadera y los gestos"
for patron in "fidelity-launcher\.py" "lanzadera\.py" "libinput-gestures" "libinput debug-events"; do
    pgrep -f "$patron" | while read -r pid; do
        [ "$pid" != "$$" ] && kill "$pid" 2>/dev/null && hecho "proceso $pid ($patron)"
    done
done
if command -v libinput-gestures-setup >/dev/null 2>&1; then
    libinput-gestures-setup stop autostop >/dev/null 2>&1 || true
fi

# ------------------------------------------------------------------ Lanzadera / FIDELITY
paso "Quitando la Lanzadera y FIDELITY OS X"
borrar "$HOME/.local/bin/lanzadera.py" "$HOME/.local/bin/lanzadera-toggle" \
       "$HOME/.config/autostart/lanzadera.desktop" \
       "$HOME/.local/share/fidelity" "$HOME/.local/bin/fidelity-launcher" \
       "$HOME/.config/autostart/fidelity-launcher.desktop" \
       "$HOME/.local/share/icons/FIDELITY" "$HOME/.local/share/icons/FIDELITY-cursors" \
       "$HOME/.icons/FIDELITY-cursors"
for dir in "$HOME/.config/gtk-4.0" "$HOME/.config/gtk-3.0"; do
    if [ -f "$dir/gtk.css" ] && grep -q 'fidelity.css' "$dir/gtk.css"; then
        grep -v 'fidelity.css' "$dir/gtk.css" > "$dir/gtk.css.tmp"; mv "$dir/gtk.css.tmp" "$dir/gtk.css"
        [ -s "$dir/gtk.css" ] || rm -f "$dir/gtk.css"
        hecho "$dir/gtk.css (línea de FIDELITY)"
    fi
    borrar "$dir/fidelity.css"
done

# ------------------------------------------------------------------ menú del logo
paso "Devolviendo el menú Aplicaciones a la barra superior"
shopt -s nullglob
borrar_sistema /usr/lib/*/wingpanel/libfidelity-menu.so
shopt -u nullglob
LC_ALL=C dpkg-divert --list 2>/dev/null | awk '/by fidelity-os-x$/ {print $3}' | while read -r original; do
    sudo dpkg-divert --package fidelity-os-x --rename --remove "$original" >/dev/null && hecho "$original"
done
sudo rmdir /usr/lib/fidelity-os-x 2>/dev/null || true

# ------------------------------------------------------------------ libinput-gestures
paso "Quitando libinput-gestures"
borrar "$HOME/.config/libinput-gestures.conf" \
       "$HOME/.config/autostart/libinput-gestures.desktop" \
       "$HOME/libinput-gestures"
borrar_sistema /usr/bin/libinput-gestures /usr/bin/libinput-gestures-setup \
               /usr/lib/systemd/user/libinput-gestures.service \
               /usr/share/applications/libinput-gestures.desktop \
               /usr/share/icons/hicolor/128x128/apps/libinput-gestures.svg \
               /etc/libinput-gestures.conf /usr/share/doc/libinput-gestures \
               /root/libinput-gestures /root/.config/libinput-gestures.conf

# ------------------------------------------------------------------ WhiteSur
paso "Quitando el tema WhiteSur"
shopt -s nullglob
borrar "$HOME"/.themes/WhiteSur* "$HOME"/.local/share/themes/WhiteSur* \
       "$HOME"/.icons/WhiteSur* "$HOME"/.local/share/icons/WhiteSur* \
       "$HOME"/WhiteSur-gtk-theme "$HOME"/WhiteSur-icon-theme "$HOME"/WhiteSur-cursors
for dir in "$HOME/.config/gtk-4.0"; do  # restos de la opción "libadwaita" de WhiteSur
    for f in "$dir/gtk.css" "$dir/gtk-dark.css" "$dir/assets"; do
        if [ -L "$f" ] && readlink "$f" | grep -qi whitesur; then borrar "$f"; fi
    done
done
borrar_sistema /usr/share/themes/WhiteSur* /usr/share/icons/WhiteSur* \
               /root/WhiteSur-gtk-theme /root/WhiteSur-icon-theme /root/WhiteSur-cursors \
               /root/.themes/WhiteSur* /root/.icons/WhiteSur* /root/.local/share/icons/WhiteSur*
shopt -u nullglob

# ------------------------------------------------------------------ apps
paso "Quitando Pantheon Tweaks y LinxPad"
for alcance in --user --system; do
    if flatpak info $alcance io.github.pantheon_tweaks.pantheon-tweaks >/dev/null 2>&1; then
        if [ "$alcance" = "--system" ]; then
            sudo flatpak uninstall -y --system io.github.pantheon_tweaks.pantheon-tweaks >/dev/null 2>&1
        else
            flatpak uninstall -y --user io.github.pantheon_tweaks.pantheon-tweaks >/dev/null 2>&1
        fi
        hecho "Pantheon Tweaks ($alcance)"
    fi
done
for paquete in linxpad sassc; do
    if dpkg -s "$paquete" >/dev/null 2>&1; then
        sudo apt-get remove -y "$paquete" >/dev/null 2>&1 && hecho "paquete $paquete"
    fi
done

# ------------------------------------------------------------------ ajustes
paso "Devolviendo la apariencia original de elementary"
for par in "org.gnome.desktop.interface gtk-theme" \
           "org.gnome.desktop.interface icon-theme" \
           "org.gnome.desktop.interface cursor-theme" \
           "org.gnome.desktop.interface font-name" \
           "org.gnome.desktop.wm.preferences button-layout" \
           "io.elementary.desktop.wm.behavior move-fullscreened-workspace" \
           "io.elementary.desktop.wm.behavior overlay-action" \
           "io.elementary.desktop.wm.behavior panel-main-menu-action"; do
    # shellcheck disable=SC2086
    gsettings reset $par 2>/dev/null && hecho "$par"
done
for clave in picture-uri picture-uri-dark; do
    fondo="$(gsettings get org.gnome.desktop.background "$clave" 2>/dev/null)"
    case "$fondo" in
        *fidelity*|*WhiteSur*|*whitesur*)
            gsettings reset org.gnome.desktop.background "$clave" && hecho "fondo de pantalla ($clave)" ;;
    esac
done

paso "Quitando el permiso de lectura del panel táctil"
if id -nG "$USER" | tr ' ' '\n' | grep -qx input; then
    sudo gpasswd -d "$USER" input >/dev/null && hecho "grupo input"
fi

echo
echo "======================================================="
echo " elementary OS ha vuelto a su aspecto original."
echo "======================================================="

INSTALADOR="$(dirname "$0")/fidelity-os-x.sh"
if [ -f "$INSTALADOR" ]; then
    echo
    read -r -p "¿Instalar ahora FIDELITY OS X? [s/N] " respuesta
    case "$respuesta" in
        s|S|si|sí|SI|Sí) exec bash "$INSTALADOR" ;;
    esac
fi
echo
echo "Reinicia el ordenador para terminar."
