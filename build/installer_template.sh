#!/bin/bash
# =====================================================================
#  @NOMBRE@ — personalización inspirada en macOS para elementary OS 8
#  Versión @VERSION@ · Licencia MIT · Todo el contenido es original.
#
#  Instalar:     bash fidelity-os-x.sh
#  Desinstalar:  bash fidelity-os-x.sh --desinstalar
#  Ver gestos:   bash fidelity-os-x.sh --gestos
#
#  Ejecútalo como tu usuario normal (no como root). Pide tu contraseña
#  una vez para instalar las dependencias del sistema.
# =====================================================================

NOMBRE="@NOMBRE@"
RENDERER="gl"            # motor de dibujo de la Lanzadera: gl, ngl o cairo
PONER_FONDO="si"         # "no" para conservar tu fondo de pantalla
ICONOS="whitesur"        # "whitesur": iconos y cursor WhiteSur de vinceliuice (GPL-3.0),
                         #   que se descargan de su repositorio oficial al instalar;
                         # "fidelity": los iconos y el cursor propios de FIDELITY

set -u
SHARE="$HOME/.local/share/fidelity"
ICONS="$HOME/.local/share/icons"
AUTOSTART="$HOME/.config/autostart/fidelity-launcher.desktop"
TOGGLE="$HOME/.local/bin/fidelity-launcher"
PREVIOUS="$SHARE/ajustes-anteriores.txt"

paso()  { echo; echo "==> $1"; }
aviso() { echo "   (aviso) $1"; }

if [ "$(id -u)" -eq 0 ]; then
    echo "Ejecútalo como tu usuario normal, no como root:  bash $(basename "$0")"
    exit 1
fi

extraer() {
    TMP="$(mktemp -d)"
    trap 'rm -rf "$TMP"' EXIT
    sed -n '/^__CONTENIDO__$/,$p' "$0" | tail -n +2 | base64 -d | tar -xz -C "$TMP" \
        || { echo "El archivo está dañado. Vuelve a descargarlo."; exit 1; }
}

parar_lanzadera() {
    for patron in "fidelity-launcher\.py" "lanzadera\.py"; do
        pgrep -f "python3.* \S*$patron" | while read -r pid; do kill "$pid" 2>/dev/null; done
    done
}

guardar() {  # guarda un ajuste antes de cambiarlo, para poder deshacerlo
    local schema="$1" key="$2" value
    value="$(gsettings get "$schema" "$key" 2>/dev/null)" || return 0
    grep -q "^$schema $key " "$PREVIOUS" 2>/dev/null || echo "$schema $key $value" >> "$PREVIOUS"
}

ajustar() {
    guardar "$1" "$2"
    gsettings set "$1" "$2" "$3" 2>/dev/null || aviso "No se pudo cambiar $1 $2."
}

css_import() {  # añade o quita la línea que carga el tema en gtk.css
    local dir="$1" accion="$2" file="$1/gtk.css" line='@import url("fidelity.css");'
    mkdir -p "$dir"
    if [ "$accion" = "poner" ]; then
        touch "$file"
        grep -qF "$line" "$file" || { printf '%s\n' "$line" | cat - "$file" > "$file.tmp" && mv "$file.tmp" "$file"; }
    elif [ -f "$file" ]; then
        grep -vF "$line" "$file" > "$file.tmp"; mv "$file.tmp" "$file"
        [ -s "$file" ] || rm -f "$file"
        rm -f "$dir/fidelity.css"
    fi
}

instalar_whitesur() {  # descarga los iconos y el cursor WhiteSur de su autor
    local d="$TMP/whitesur"
    mkdir -p "$d"
    git clone -q --depth=1 https://github.com/vinceliuice/WhiteSur-icon-theme.git "$d/icons" \
        && (cd "$d/icons" && ./install.sh >/dev/null 2>&1) \
        && git clone -q --depth=1 https://github.com/vinceliuice/WhiteSur-cursors.git "$d/cursors" \
        && (cd "$d/cursors" && ./install.sh >/dev/null 2>&1) \
        && [ -d "$ICONS/WhiteSur" ] && [ -d "$ICONS/WhiteSur-cursors" ]
}

quitar_menu_panel() {  # devuelve el menú "Aplicaciones" original
    local dir="$1"
    sudo rm -f "$dir/libfidelity-menu.so"
    if dpkg-divert --list "$dir/libslingshot.so" 2>/dev/null | grep -q fidelity-os-x; then
        sudo dpkg-divert --package fidelity-os-x --rename --remove "$dir/libslingshot.so" >/dev/null
    fi
    sudo rmdir /usr/lib/fidelity-os-x 2>/dev/null || true
}

instalar_menu_panel() {  # compila el menú del logo contra el panel instalado
    local log="$SHARE/menu-panel.log" wpver dir devpkg cand antes despues nuevos pc vapi ok=1
    : > "$log"

    # El panel de elementary se llama io.elementary.wingpanel (antes, wingpanel).
    wpver="$(dpkg-query -W -f='${Version}' io.elementary.wingpanel 2>/dev/null)"
    [ -n "$wpver" ] || wpver="$(dpkg-query -W -f='${Version}' wingpanel 2>/dev/null)"
    echo "panel: ${wpver:-no encontrado}" >> "$log"
    if [ -z "$wpver" ]; then
        aviso "No se encontró el panel de elementary; se mantiene el menú original."
        return 1
    fi
    if [ "${wpver%%.*}" != "8" ]; then
        aviso "Versión del panel no compatible ($wpver); se mantiene el menú original."
        return 1
    fi
    dir="$(dirname "$(ls /usr/lib/*/wingpanel/libslingshot.so 2>/dev/null | head -n 1)")"
    [ -f "$dir/libslingshot.so" ] || dir="$(ls -d /usr/lib/*/wingpanel 2>/dev/null | head -n 1)"
    echo "carpeta: ${dir:-no encontrada}" >> "$log"
    if [ ! -d "$dir" ]; then
        aviso "No se encontró la carpeta del panel; se mantiene el menú original."
        return 1
    fi

    # Paquete de desarrollo del panel: el que tiene exactamente su misma versión.
    # (LC_ALL=C: apt traduce "Candidate:" según el idioma del sistema)
    devpkg=""
    local candidatos version_cand
    candidatos="libwingpanel-dev $(LC_ALL=C apt-cache search --names-only '^libwingpanel.*-dev$' 2>/dev/null | awk '{print $1}')"
    for criterio in exacta base mayor; do
        for cand in $candidatos; do
            version_cand="$(LC_ALL=C apt-cache policy "$cand" 2>/dev/null | awk '/Candidate:/ {print $2}')"
            [ -n "$version_cand" ] && [ "$version_cand" != "(none)" ] || continue
            echo "candidato: $cand $version_cand" >> "$log"
            case "$criterio" in
                exacta) [ "$version_cand" = "$wpver" ] || continue ;;
                base)   [ "${version_cand%%+*}" = "${wpver%%+*}" ] || continue ;;
                mayor)  [ "${version_cand%%.*}" = "8" ] || continue ;;
            esac
            devpkg="$cand"
            break 2
        done
    done
    echo "paquete de desarrollo: ${devpkg:-no encontrado}" >> "$log"
    if [ -z "$devpkg" ]; then
        aviso "No se encontró el paquete de desarrollo del panel ($wpver)."
        return 1
    fi

    echo "   Descargando las herramientas para compilar (puede tardar unos minutos)…"
    antes="$(dpkg-query -W -f='${Package}\n' | sort)"
    if sudo apt-get install -y --no-install-recommends valac gcc libc6-dev pkgconf \
            libgee-0.8-dev libgtk-3-dev libglib2.0-dev "$devpkg" >> "$log" 2>&1; then
        pc="$(dpkg -L "$devpkg" 2>/dev/null | grep '\.pc$' | head -n 1)"
        vapi="$(dpkg -L "$devpkg" 2>/dev/null | grep '\.vapi$' | head -n 1)"
        pc="$(basename "${pc%.pc}")"
        vapi="$(basename "${vapi%.vapi}")"
        echo "pkg-config: $pc · vapi: $vapi" >> "$log"
        echo "   Compilando el menú…"
        if [ -n "$pc" ] && [ -n "$vapi" ] && (
               cd "$TMP/panel" &&
               valac -C --library=fidelity-menu --pkg "$vapi" --pkg gtk+-3.0 --pkg gmodule-2.0 \
                     --pkg gio-unix-2.0 fidelity-menu.vala &&
               # shellcheck disable=SC2046
               gcc -shared -fPIC -O2 -w -o libfidelity-menu.so fidelity-menu.c \
                   $(pkg-config --cflags --libs "$pc" gtk+-3.0 gmodule-2.0 gio-unix-2.0)
           ) >> "$log" 2>&1; then
            sudo install -m 644 "$TMP/panel/libfidelity-menu.so" "$dir/libfidelity-menu.so"
            if [ -f "$dir/libslingshot.so" ] && \
               ! dpkg-divert --list "$dir/libslingshot.so" 2>/dev/null | grep -q fidelity-os-x; then
                sudo mkdir -p /usr/lib/fidelity-os-x
                sudo dpkg-divert --package fidelity-os-x --divert /usr/lib/fidelity-os-x/libslingshot.so \
                    --rename --add "$dir/libslingshot.so" >> "$log" 2>&1
            fi
            echo "$dir" > "$SHARE/panel-dir"
            ok=0
        else
            aviso "No se pudo compilar el menú del logo; se mantiene el original."
        fi
    else
        aviso "No se pudieron instalar las herramientas para el menú del logo."
    fi

    echo "   Retirando las herramientas de compilación…"
    despues="$(dpkg-query -W -f='${Package}\n' | sort)"
    nuevos="$(comm -13 <(echo "$antes") <(echo "$despues") | tr '\n' ' ')"
    if [ -n "${nuevos// /}" ]; then
        # shellcheck disable=SC2086
        sudo apt-get purge -y $nuevos >> "$log" 2>&1 || true
    fi
    [ "$ok" -eq 0 ] || aviso "Detalles en $log"
    return $ok
}

# ------------------------------------------------------------------ gestos
if [ "${1:-}" = "--gestos" ]; then
    if [ -f "$SHARE/fidelity-launcher.py" ]; then
        exec python3 "$SHARE/fidelity-launcher.py" --gestos
    fi
    extraer
    python3 "$TMP/share/fidelity-launcher.py" --gestos
    exit 0
fi

# ------------------------------------------------------------------ desinstalar
if [ "${1:-}" = "--desinstalar" ]; then
    paso "Quitando $NOMBRE"
    if [ -f "$SHARE/panel-dir" ]; then
        sudo -v || exit 1
        quitar_menu_panel "$(cat "$SHARE/panel-dir")"
    fi
    parar_lanzadera
    rm -f "$AUTOSTART" "$TOGGLE"
    css_import "$HOME/.config/gtk-4.0" quitar
    css_import "$HOME/.config/gtk-3.0" quitar
    rm -rf "$ICONS/FIDELITY" "$ICONS/FIDELITY-cursors"
    [ -L "$HOME/.icons/FIDELITY-cursors" ] && rm -f "$HOME/.icons/FIDELITY-cursors"
    if [ "$(cat "$SHARE/iconos" 2>/dev/null)" = "whitesur" ]; then
        rm -rf "$ICONS"/WhiteSur "$ICONS"/WhiteSur-dark "$ICONS"/WhiteSur-light "$ICONS"/WhiteSur-cursors
    fi
    if [ -f "$PREVIOUS" ]; then
        paso "Recuperando tus ajustes anteriores"
        while read -r schema key value; do
            gsettings set "$schema" "$key" "$value" 2>/dev/null || true
        done < "$PREVIOUS"
    fi
    rm -rf "$SHARE"
    echo
    echo "Listo. $NOMBRE se ha desinstalado y tus ajustes anteriores han vuelto."
    echo "Cierra sesión y vuelve a entrar para que todo se refresque."
    exit 0
fi

# ------------------------------------------------------------------ instalar
echo "Instalando $NOMBRE…"
extraer

paso "Pidiendo permisos de administrador (tu contraseña)"
sudo -v || exit 1

paso "Instalando lo necesario del sistema"
sudo apt-get update -qq
sudo apt-get install -y python3 python3-gi gir1.2-gtk-4.0 libinput-tools libglib2.0-bin librsvg2-common git \
    || { echo "No se pudieron instalar las dependencias. ¿Hay conexión a internet?"; exit 1; }

paso "Permiso para leer los gestos del panel táctil"
sudo gpasswd -a "$USER" input >/dev/null
NECESITA_REINICIO="no"
id -nG | tr ' ' '\n' | grep -qx input || NECESITA_REINICIO="si"

paso "Retirando versiones anteriores de la Lanzadera (si las hay)"
[ -f "$HOME/.local/bin/lanzadera.py" ] && python3 "$HOME/.local/bin/lanzadera.py" --uninstall >/dev/null 2>&1
if command -v libinput-gestures-setup >/dev/null 2>&1; then
    libinput-gestures-setup stop autostop >/dev/null 2>&1 || true
    aviso "libinput-gestures desactivado: $NOMBRE ya trae sus propios gestos."
fi
parar_lanzadera

paso "Copiando archivos"
mkdir -p "$SHARE" "$ICONS" "$HOME/.local/bin" "$(dirname "$AUTOSTART")" "$HOME/.icons"
cp "$TMP/share/fidelity-launcher.py" "$TMP/share/LICENSE" "$SHARE/"
sed -i "s/^RENDERER = \"[a-z]*\"/RENDERER = \"$RENDERER\"/" "$SHARE/fidelity-launcher.py"
rm -rf "$ICONS/FIDELITY" "$ICONS/FIDELITY-cursors"
cp -a "$TMP/icons/FIDELITY" "$TMP/icons/FIDELITY-cursors" "$ICONS/"
ln -sfn "$ICONS/FIDELITY-cursors" "$HOME/.icons/FIDELITY-cursors"
command -v gtk-update-icon-cache >/dev/null && gtk-update-icon-cache -q -f -t "$ICONS/FIDELITY" 2>/dev/null
mkdir -p "$HOME/.config/gtk-4.0" "$HOME/.config/gtk-3.0"
cp "$TMP/theme/gtk4.css" "$HOME/.config/gtk-4.0/fidelity.css"
cp "$TMP/theme/gtk3.css" "$HOME/.config/gtk-3.0/fidelity.css"
css_import "$HOME/.config/gtk-4.0" poner
css_import "$HOME/.config/gtk-3.0" poner

paso "Aplicando el aspecto"
actual="$(gsettings get org.gnome.desktop.interface gtk-theme 2>/dev/null)"
case "$actual" in
    *io.elementary.stylesheet*) ;;  # ya usa el estilo de elementary: se respeta el color
    *) ajustar org.gnome.desktop.interface gtk-theme "io.elementary.stylesheet.blueberry" ;;
esac
TEMA_ICONOS="FIDELITY"
TEMA_CURSOR="FIDELITY-cursors"
if [ "$ICONOS" = "whitesur" ]; then
    echo "   Descargando los iconos y el cursor WhiteSur (de vinceliuice)…"
    if instalar_whitesur; then
        TEMA_ICONOS="WhiteSur"
        TEMA_CURSOR="WhiteSur-cursors"
        echo "whitesur" > "$SHARE/iconos"
    else
        aviso "No se pudo descargar WhiteSur; se usan los iconos propios de FIDELITY."
    fi
fi
ajustar org.gnome.desktop.interface icon-theme "$TEMA_ICONOS"
ajustar org.gnome.desktop.interface cursor-theme "$TEMA_CURSOR"
ajustar org.gnome.desktop.wm.preferences button-layout "close,minimize,maximize:"
ajustar io.elementary.desktop.wm.behavior move-fullscreened-workspace false
if [ "$PONER_FONDO" = "si" ]; then
    cp "$TMP/share/fidelity-wallpaper.jpg" "$SHARE/"
    ajustar org.gnome.desktop.background picture-uri "file://$SHARE/fidelity-wallpaper.jpg"
    ajustar org.gnome.desktop.background picture-uri-dark "file://$SHARE/fidelity-wallpaper.jpg"
fi

paso "Activando la Lanzadera y los gestos"
cat > "$AUTOSTART" <<EOF
[Desktop Entry]
Type=Application
Name=$NOMBRE — Lanzadera
Exec=python3 $SHARE/fidelity-launcher.py --background
NoDisplay=true
X-GNOME-Autostart-enabled=true
EOF
cat > "$TOGGLE" <<EOF
#!/bin/sh
# Abre o cierra la Lanzadera (útil para un atajo de teclado).
gdbus call --session --dest es.fidelity.Launcher --object-path /es/fidelity/Launcher \\
  --method org.freedesktop.Application.Activate '@a{sv} {}' >/dev/null 2>&1 \\
  || exec python3 $SHARE/fidelity-launcher.py
EOF
chmod +x "$TOGGLE"

paso "Poniendo el logo de elementary con su menú en la barra superior"
if instalar_menu_panel; then
    ajustar io.elementary.desktop.wm.behavior overlay-action "$TOGGLE"
    ajustar io.elementary.desktop.wm.behavior panel-main-menu-action "$TOGGLE"
fi

setsid python3 "$SHARE/fidelity-launcher.py" --background >/dev/null 2>&1 < /dev/null &

echo
echo "======================================================="
echo " $NOMBRE instalado."
echo
echo " Pellizca con 4 dedos para abrir la Lanzadera."
echo " Para quitarlo:  bash $(basename "$0") --desinstalar"
echo "======================================================="
echo
echo "Hay que reiniciar el ordenador para aplicar todos los cambios."
if [ -t 0 ]; then
    read -r -p "¿Reiniciar ahora? [S/n] " respuesta
    case "$respuesta" in
        n|N|no|NO|No)
            echo "De acuerdo. Reinicia cuando puedas para ver $NOMBRE completo." ;;
        *)
            echo "Reiniciando…"
            sleep 1
            systemctl reboot 2>/dev/null || sudo systemctl reboot ;;
    esac
else
    echo "Reinicia cuando puedas para ver $NOMBRE completo."
fi
exit 0

__CONTENIDO__
