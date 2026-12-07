# FIDELITY OS X

Personalización inspirada en macOS para **elementary OS 8**: menú del logo arriba a la izquierda, Lanzadera a pantalla completa que se abre con un pellizco, Dock con zoom, ventanas con botones de semáforo y mucho más. Todo se instala con un solo comando.

![Lanzadera de FIDELITY OS X](docs/lanzadera.png)

| Menú del logo | Dock con zoom | Carpeta Utilidades |
|---|---|---|
| ![Menú del logo](docs/menu-logo.png) | ![Dock con zoom](docs/dock-zoom.png) | ![Carpeta Utilidades](docs/carpeta.png) |

## Qué incluye

- **Menú del logo**: el logo de elementary arriba a la izquierda, con Acerca de este equipo, Configuración del sistema, AppCenter, Lanzadera, Reposo, Reiniciar, Apagar, Bloquear pantalla y Cerrar sesión.
- **Lanzadera**: todas tus apps a pantalla completa, en páginas de 7 por fila, con búsqueda instantánea, carpeta automática de Utilidades, fondo esmerilado y animación de zoom.
- **Gestos**: junta el pulgar y tres dedos en el panel táctil para abrir la Lanzadera y sepáralos para cerrarla. La tecla Super también la abre.
- **Dock con zoom**: el icono que señalas se amplía.
- **Ventanas**: botones de colores tipo semáforo a la izquierda, sombras amplias y botones de barra sin marco.
- **Iconos y cursor WhiteSur**, de [vinceliuice](https://github.com/vinceliuice), descargados de sus repositorios oficiales. Si lo prefieres, puedes usar los iconos y el cursor propios de FIDELITY.
- **Fondo de pantalla** original.

---

## Instalación

### Requisitos

- **elementary OS 8** (probado en 8.1).
- **Conexión a internet** durante la instalación.
- Un **panel táctil** para los gestos (todo lo demás funciona sin él).
- Unos **5 minutos**.

### 1. Descarga el instalador

Elige una de estas opciones:

**Opción A — Desde el navegador:** entra en la carpeta [`dist`](dist) de este repositorio, abre `fidelity-os-x.sh` y pulsa el botón de descarga. Se guardará en tu carpeta **Descargas**.

**Opción B — Desde la Terminal:**

```bash
cd ~/Descargas
wget https://raw.githubusercontent.com/rafabasante-eng/FIDELITY-OS-X/main/dist/fidelity-os-x.sh
```

**Opción C — Clonando el repositorio:**

```bash
git clone https://github.com/rafabasante-eng/FIDELITY-OS-X.git
cd FIDELITY-OS-X/dist
```

### 2. Ejecuta el instalador

Abre la **Terminal** como tu usuario normal (no como root), ve a la carpeta donde está el archivo y ejecuta:

```bash
bash fidelity-os-x.sh
```

- Te pedirá **tu contraseña** una vez, para instalar lo que necesita del sistema.
- Verás los pasos según avanzan. El de **"Poniendo el logo de elementary…"** es el más lento (puede tardar unos minutos): descarga las herramientas para preparar el menú del logo en tu equipo y las borra al terminar.
- No cierres la Terminal ni pulses `Ctrl + C` mientras trabaja.

### 3. Reinicia

Al terminar, el instalador pregunta:

```
¿Reiniciar ahora? [S/n]
```

Pulsa **Enter** y el ordenador se reiniciará. Al volver, ya tendrás FIDELITY OS X.

### 4. Pruébalo

- **Pellizca con 4 dedos** (pulgar + 3) en el panel táctil, o pulsa la tecla **Super**, para abrir la Lanzadera.
- Haz clic en el **logo** de arriba a la izquierda para ver su menú.
- Pasa el ratón por el **Dock**.

---

## Uso

| Acción | Cómo |
|---|---|
| Abrir la Lanzadera | Pellizco con 4 dedos, tecla Super o *Lanzadera* en el menú del logo |
| Cerrar la Lanzadera | Separar los dedos, `Esc` o clic en el fondo |
| Cambiar de página | Dos dedos a izquierda o derecha, rueda del ratón o flechas ← → |
| Buscar una app | Empieza a escribir con la Lanzadera abierta |
| Abrir la primera app encontrada | `Enter` |

## Ajustes

Antes de instalar puedes abrir `fidelity-os-x.sh` con un editor de texto y cambiar las primeras líneas:

| Ajuste | Opciones |
|---|---|
| `RENDERER` | `gl` (por defecto), `ngl` o `cairo`. Usa `cairo` si la Lanzadera se ve en negro. |
| `PONER_FONDO` | `si` (por defecto) o `no` para conservar tu fondo de pantalla. |
| `ICONOS` | `whitesur` (por defecto) o `fidelity` para usar los iconos y el cursor propios. |

Después de instalar, al principio de `~/.local/share/fidelity/fidelity-launcher.py` puedes ajustar el tamaño de los iconos, la oscuridad del fondo y la sensibilidad de los gestos.

## Actualizar

Descarga la versión nueva de `fidelity-os-x.sh` y vuelve a ejecutarla. No hace falta desinstalar antes: se instala encima y conserva tus ajustes originales.

## Desinstalar

```bash
bash fidelity-os-x.sh --desinstalar
```

Devuelve el menú "Aplicaciones" original y restaura el tema, los iconos, el cursor, los botones, la tecla Super y el fondo que tenías antes. Cierra sesión y vuelve a entrar para ver el resultado.

### Empezar desde cero

Si antes habías instalado otros temas tipo Mac (WhiteSur a mano, Pantheon Tweaks, libinput-gestures…), puedes dejar elementary como recién instalado con [`limpiar-elementary.sh`](dist/limpiar-elementary.sh). No toca tus documentos, fotos ni descargas:

```bash
bash limpiar-elementary.sh
```

Si `fidelity-os-x.sh` está en la misma carpeta, al terminar te ofrece instalarlo.

---

## Solución de problemas

**No aparece el logo arriba a la izquierda.** Cierra sesión y vuelve a entrar. Si sigue igual, el registro dirá qué ha pasado:

```bash
tail -30 ~/.local/share/fidelity/menu-panel.log
```

**El pellizco no hace nada.** Comprueba que has reiniciado después de instalar. Para ver qué gestos detecta tu panel táctil:

```bash
bash fidelity-os-x.sh --gestos
```

**La Lanzadera se ve en negro.** Cambia `RENDERER="gl"` por `RENDERER="cairo"` al principio de `fidelity-os-x.sh` y vuelve a instalar.

**Algún pellizco falla de vez en cuando.** Es normal en algunos paneles: a veces pierden el pulgar. Por eso deslizar 3 dedos hacia abajo también abre la Lanzadera.

---

## Para desarrolladores

```
src/      Lanzadera (Python + GTK4), menú del panel (Vala) y tema de ventanas (CSS)
build/    Generadores de iconos, cursor y fondo, y el empaquetador del instalador
dist/     Instalador listo para usar y script de limpieza
docs/     Capturas
```

Para generar el instalador a partir del código hacen falta `python3-gi`, `gir1.2-gtk-4.0` y `librsvg2-bin`:

```bash
python3 build/build_installer.py
```

---

## English

A macOS-inspired customization for **elementary OS 8**: a logo menu in the top-left corner, a full-screen launcher opened with a pinch gesture, Dock zoom, traffic-light window buttons and more.

1. Download [`dist/fidelity-os-x.sh`](dist/fidelity-os-x.sh).
2. Run `bash fidelity-os-x.sh` as your normal user (not root). It asks for your password once.
3. Reboot when prompted.

Uninstall with `bash fidelity-os-x.sh --desinstalar`.

## Créditos / Credits

- Iconos y cursor WhiteSur / WhiteSur icons and cursor: [vinceliuice/WhiteSur-icon-theme](https://github.com/vinceliuice/WhiteSur-icon-theme), [vinceliuice/WhiteSur-cursors](https://github.com/vinceliuice/WhiteSur-cursors) (GPL-3.0). No forman parte de este repositorio: el instalador los descarga de su autor. / Not included in this repository: the installer downloads them from their author.

El resto del código, el tema de ventanas, los iconos y el cursor propios de FIDELITY y el fondo son originales. No se incluye ningún recurso de Apple. El logo del menú es el que ya trae elementary OS: no se copia ni se distribuye.

---

*No afiliado a Apple Inc. macOS y OS X son marcas comerciales de Apple Inc. / Not affiliated with Apple Inc. macOS and OS X are trademarks of Apple Inc.*

Licencia MIT — ver [LICENSE](LICENSE).
