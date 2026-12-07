/*
 * Menú del logo de FIDELITY OS X: indicador para Wingpanel 8 (elementary OS 8).
 *
 * Ocupa el sitio del menú "Aplicaciones" de la barra superior con el logo del
 * sistema (el que trae instalado elementary, no se incluye ninguna imagen) y
 * un menú con las opciones habituales del equipo, al estilo del Mac.
 *
 * Licencia MIT.
 */

[DBus (name = "org.gnome.SessionManager")]
interface Fidelity.SessionManager : Object {
    public abstract async void logout (uint mode) throws GLib.Error;
    public abstract async void reboot () throws GLib.Error;
    public abstract async void shutdown () throws GLib.Error;
}

[DBus (name = "org.gnome.ScreenSaver")]
interface Fidelity.ScreenSaver : Object {
    public abstract async void @lock () throws GLib.Error;
}

[DBus (name = "org.freedesktop.login1.Manager")]
interface Fidelity.Login1 : Object {
    public abstract async void suspend (bool interactive) throws GLib.Error;
}

public delegate void Fidelity.MenuAction ();

public class Fidelity.Menu : Wingpanel.Indicator {
    private Gtk.Image logo;
    private Gtk.Box menu;

    public Menu () {
        Object (code_name: Wingpanel.Indicator.APP_LAUNCHER);
    }

    construct {
        var icon = new GLib.ThemedIcon.from_names ({
            "distributor-logo-symbolic", "distributor-logo", "start-here-symbolic"
        });
        logo = new Gtk.Image.from_gicon (icon, Gtk.IconSize.MENU) {
            pixel_size = 18,
            margin_start = 6,
            margin_end = 6
        };

        menu = new Gtk.Box (Gtk.Orientation.VERTICAL, 0) {
            margin_top = 3,
            margin_bottom = 3,
            width_request = 240
        };

        add_item ("Acerca de este equipo", () => open_uri ("settings://about"));
        add_separator ();
        add_item ("Configuración del sistema…", () => open_uri ("settings://"));
        add_item ("AppCenter…", () => launch_app ("io.elementary.appcenter.desktop"));
        add_separator ();
        add_item ("Lanzadera", open_launcher);
        add_separator ();
        add_item ("Reposo", () => suspend.begin ());
        add_item ("Reiniciar…", () => session_action.begin ("reboot"));
        add_item ("Apagar…", () => session_action.begin ("shutdown"));
        add_separator ();
        add_item ("Bloquear pantalla", () => lock_screen.begin ());
        add_item ("Cerrar la sesión de %s…".printf (user_name ()),
                  () => session_action.begin ("logout"));

        menu.show_all ();
        visible = true;
    }

    private void add_item (string label, owned Fidelity.MenuAction action) {
        var button = new Gtk.ModelButton () {
            text = label
        };
        button.clicked.connect (() => {
            close ();
            action ();
        });
        menu.add (button);
    }

    private void add_separator () {
        menu.add (new Gtk.Separator (Gtk.Orientation.HORIZONTAL) {
            margin_top = 3,
            margin_bottom = 3
        });
    }

    private static string user_name () {
        var name = Environment.get_real_name ();
        if (name == null || name == "" || name == "Unknown") {
            name = Environment.get_user_name ();
        }
        return name;
    }

    private void open_uri (string uri) {
        try {
            AppInfo.launch_default_for_uri (uri, null);
        } catch (Error e) {
            warning ("No se pudo abrir %s: %s", uri, e.message);
            launch_app ("io.elementary.settings.desktop");
        }
    }

    private void launch_app (string id) {
        var info = new DesktopAppInfo (id);
        if (info == null) {
            warning ("No se encontró %s", id);
            return;
        }
        try {
            info.launch (null, null);
        } catch (Error e) {
            warning ("No se pudo abrir %s: %s", id, e.message);
        }
    }

    private void open_launcher () {
        var toggle = Path.build_filename (Environment.get_home_dir (), ".local", "bin", "fidelity-launcher");
        try {
            Process.spawn_command_line_async (Shell.quote (toggle));
        } catch (Error e) {
            warning ("No se pudo abrir la Lanzadera: %s", e.message);
        }
    }

    private async void suspend () {
        try {
            Fidelity.Login1 login1 = yield Bus.get_proxy (
                BusType.SYSTEM, "org.freedesktop.login1", "/org/freedesktop/login1");
            yield login1.suspend (true);
        } catch (Error e) {
            warning ("No se pudo suspender: %s", e.message);
        }
    }

    /* Reiniciar, apagar y cerrar sesión piden confirmación con el diálogo
     * propio de elementary, igual que su menú de sesión. */
    private async void session_action (string action) {
        try {
            Fidelity.SessionManager session = yield Bus.get_proxy (
                BusType.SESSION, "org.gnome.SessionManager", "/org/gnome/SessionManager");
            switch (action) {
                case "reboot":
                    yield session.reboot ();
                    break;
                case "shutdown":
                    yield session.shutdown ();
                    break;
                default:
                    yield session.logout (0);
                    break;
            }
        } catch (Error e) {
            if (!(e is IOError.CANCELLED)) {
                warning ("No se pudo completar \"%s\": %s", action, e.message);
            }
        }
    }

    private async void lock_screen () {
        try {
            Fidelity.ScreenSaver saver = yield Bus.get_proxy (
                BusType.SESSION, "org.gnome.ScreenSaver", "/org/gnome/ScreenSaver");
            yield saver.@lock ();
        } catch (Error e) {
            warning ("No se pudo bloquear: %s", e.message);
        }
    }

    public override Gtk.Widget get_display_widget () {
        return logo;
    }

    public override Gtk.Widget? get_widget () {
        return menu;
    }

    public override void opened () {}

    public override void closed () {}
}

public Wingpanel.Indicator? get_indicator (Module module, Wingpanel.IndicatorManager.ServerType server_type) {
    if (server_type != Wingpanel.IndicatorManager.ServerType.SESSION) {
        return null;
    }
    return new Fidelity.Menu ();
}
