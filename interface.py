"""
Interfaz gráfica del proyecto.

Este archivo junta la parte visual de Tkinter/customtkinter con la logica
del proyecto que ya vive en aircraft.py, airport.py y LEBL.py. La idea basica
es:

1. Cargar datos desde ficheros de texto.
2. Guardar esos datos en AppState, para que todos los botones trabajen sobre
   el mismo estado.
3. Dibujar las listas, graficos, mapas y ocupacion de puertas en los paneles de la
   ventana.
4. Recalcular la ocupacion por horas sin modificar accidentalmente las listas
   originales de vuelos.
"""

import os
import tkinter as tk
import tkinter.font as tkfont
from collections import Counter
from contextlib import contextmanager
from dataclasses import dataclass, field
from tkinter import filedialog, messagebox

import customtkinter
import matplotlib.pyplot as pyplot
import tkintermapview
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from PIL import Image, ImageDraw, ImageTk

from aircraft import (
    HarvesineDistance,
    LoadArrivals,
    LoadDepartures,
    LongDistanceArrivals,
    MapFlights,
    MergeMovements,
    PlotAirlines,
    PlotArrivals,
    PlotFlightsType,
    SaveFlights,
)
from airport import (
    AddAirport,
    Airport,
    FormatDecimals,
    GetAirport,
    IsSchengenAirport,
    LoadAirports,
    MapAirports,
    PlotAirports,
    RemoveAirport,
    SaveSchengenAirports,
    SetSchengen,
)
from LEBL import (
    AssignGate,
    GateOccupancy,
    LoadAirportStructure,
    SearchTerminal,
)


HOURS = [f"{hour}:00" for hour in range(24)]
TEXTBOX_LIGHT = {"fg_color": "White", "text_color": "Black"}
TEXTBOX_DARK = {"fg_color": "#101010", "text_color": "White"}
TOOLTIP_LIGHT = {"bg": "white", "fg": "black", "border": "#c9b85f"}
TOOLTIP_DARK = {"bg": "#262626", "fg": "white", "border": "#666666"}
SATURATION_BAR_LENGTH = 10


@dataclass
class AppState:
    """Datos que la interfaz necesita recordar mientras el programa está abierto.

    Tenerlo en una sola clase evita variables globales sueltas. Por ejemplo,
    cuando se cargan llegadas, salidas o Barcelona, se guardan aqui y cualquier
    botón posterior puede reutilizar esos datos.
    """

    airports: list = field(default_factory=list)
    arrivals: list = field(default_factory=list)
    departures: list = field(default_factory=list)
    aircrafts: list = field(default_factory=list)
    bcn: object = None
    terminal_file: str = ""
    hourly_snapshots: dict = field(default_factory=dict)


class AirportDataDialog:
    """Ventana pequeña para pedir al usuario los datos de un aeropuerto nuevo."""

    def __init__(self, parent):
        self.icao = ""
        self.latitude = None
        self.longitude = None

        self.window = tk.Toplevel(parent)
        self.window.title("Informacion del aeropuerto")
        self.window.transient(parent)
        self.window.grab_set()

        self.icao_entry = self._add_entry("Codigo ICAO", 0)
        self.lat_entry = self._add_entry("Latitud", 1)
        self.lon_entry = self._add_entry("Longitud", 2)

        close_button = tk.Button(
            self.window,
            text="Anadir aeropuerto",
            bg="white",
            fg="black",
            command=self._close,
        )
        close_button.grid(row=3, column=0, padx=5, pady=5, sticky="nsew")

        self.window.wait_window()

    def _add_entry(self, label, row):
        frame = tk.LabelFrame(self.window, text=label)
        frame.grid(row=row, column=0, padx=5, pady=5, sticky="nsew")
        frame.rowconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)

        entry = tk.Entry(frame)
        entry.grid(row=0, column=0, padx=5, pady=5, sticky="nsew")
        return entry

    def _close(self):
        try:
            self.icao = self.icao_entry.get().strip().upper()
            self.latitude = float(self.lat_entry.get())
            self.longitude = float(self.lon_entry.get())
            self.window.destroy()
        except ValueError:
            messagebox.showinfo("Error", "Latitud y longitud deben ser numeros.")


class IcaoDialog:
    """Ventana pequeña que solo pide un codigo ICAO al usuario."""

    def __init__(self, parent):
        self.icao = ""

        self.window = tk.Toplevel(parent)
        self.window.title("Informacion del aeropuerto")
        self.window.transient(parent)
        self.window.grab_set()

        frame = tk.LabelFrame(self.window, text="Codigo ICAO")
        frame.grid(row=0, column=0, padx=5, pady=5, sticky="nsew")
        frame.rowconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)

        self.icao_entry = tk.Entry(frame)
        self.icao_entry.grid(row=0, column=0, padx=5, pady=5, sticky="nsew")

        close_button = tk.Button(
            self.window,
            text="Introducir",
            bg="white",
            fg="black",
            command=self._close,
        )
        close_button.grid(row=1, column=0, padx=5, pady=5, sticky="nsew")

        self.window.wait_window()

    def _close(self):
        self.icao = self.icao_entry.get().strip().upper()
        self.window.destroy()


class AirportApp:
    """Aplicacion principal.

    Construye la ventana, crea los paneles, conecta los botones con sus
    funciones y mantiene sincronizados los datos visibles con AppState.
    """

    def __init__(self):
        # Carpeta del proyecto. Se usa para resolver rutas relativas y para
        # que los modulos antiguos encuentren ficheros auxiliares como
        # T1_Airlines.txt o T2_Airlines.txt cuando sea necesario.
        self.project_dir = os.path.dirname(os.path.abspath(__file__))

        # Estado de datos cargados y objetos auxiliares de interfaz.
        self.state = AppState()
        self.map_images = []

        # Estado visual: tema claro/oscuro, colores originales de botones,
        # textboxes que hay que repintar y tooltip activo.
        self.dark_mode = False
        self._button_colors = {}
        self._themed_textboxes = []
        self._tooltip_window = None

        # Ventana raiz de Tkinter. Todo lo demas cuelga de self.root.
        self.root = tk.Tk()
        self.root.title("Administrador de aeropuertos")
        self.root.geometry("1200x800")

        # Se crea la estructura visual y se rellenan las cajas con mensajes
        # iniciales para que la app no aparezca vacia.
        self._build_layout()
        self._apply_titlebar_theme()
        self.refresh_airports()
        self.refresh_flights()
        self.refresh_gate_occupancy_for_hour()

    def run(self):
        """Arranca el bucle de Tkinter; a partir de aqui la ventana responde."""

        self.root.mainloop()

    # ------------------------------------------------------------------
    # Layout: construccion de la ventana y de sus paneles
    # ------------------------------------------------------------------
    def _build_layout(self):
        """Crea la distribucion principal de la ventana.

        Tkinter coloca widgets con grid(...): filas y columnas. Los pesos de
        rowconfigure/columnconfigure indican que zonas crecen mas cuando se
        agranda la ventana.
        """

        self.root.rowconfigure(0, weight=1)
        self.root.rowconfigure(1, weight=1)
        self.root.columnconfigure(0, weight=0)
        self.root.columnconfigure(1, weight=4)
        self.root.columnconfigure(2, weight=5)
        self.root.columnconfigure(3, weight=6)

        self.button_space = customtkinter.CTkScrollableFrame(
            self.root,
            fg_color="white",
            width=150,
        )
        self.button_space.grid(row=0, column=0, rowspan=2, padx=5, pady=5, sticky="nsew")
        self.button_space.columnconfigure(0, weight=1)

        self._build_airport_panel()
        self._build_flight_panel()
        self._build_canvas_panel()
        self._build_barcelona_panel()
        self._build_theme_panel()

    def _build_airport_panel(self):
        """Crea el grupo de botones y la caja de texto de aeropuertos."""

        frame_buttons = self._button_group("Aeropuertos", 0)
        self._add_button(frame_buttons, "Cargar aeropuertos", "pink", self.load_airports, 0)
        self._add_button(frame_buttons, "Anadir aeropuerto", "pink", self.add_airport, 1)
        self._add_button(frame_buttons, "Eliminar aeropuerto", "pink", self.delete_airport, 2)
        self._add_button(frame_buttons, "Assignar aeropuertos\nSchengen", "pink", self.set_schengen, 3)
        self._add_button(frame_buttons, "Guardar aeropuertos\nSchengen", "pink", self.save_schengen_airports, 4)
        self._add_button(frame_buttons, "Grafico aeropuertos\nSchengen", "light yellow", self.plot_airports, 5)
        self._add_button(frame_buttons, "Mapa de aeropuertos\n(Interfaz)", "light blue", self.map_airports_in_canvas, 6)
        self._add_button(frame_buttons, "Mapa de aeropuertos\n(Google Earth)", "light blue", self.map_airports_google, 7)

        frame_text = tk.LabelFrame(self.root, text="Aeropuertos")
        frame_text.grid(row=0, column=1, padx=5, pady=5, sticky="nsew")
        frame_text.rowconfigure(0, weight=0)
        frame_text.rowconfigure(1, weight=1)
        frame_text.columnconfigure(0, weight=1)

        self.airports_text_box = customtkinter.CTkTextbox(
            frame_text,
            text_color="Black",
            fg_color="White",
            activate_scrollbars=True,
            font=("Consolas", 11),
            wrap="none",
        )
        self.airports_text_box.grid(row=1, column=0, padx=5, pady=5, sticky="nsew")
        self._register_textbox(self.airports_text_box)
        self.airport_search_entry = self._build_search_bar(frame_text, self.airports_text_box, row=0)

    def _build_flight_panel(self):
        """Crea el grupo de botones y la caja de texto de vuelos."""

        frame_buttons = self._button_group("Llegadas", 1)
        self._add_button(frame_buttons, "Cargar llegadas", "pink", self.load_arrivals, 0)
        self._add_button(frame_buttons, "Guardar llegadas", "pink", self.save_arrivals, 1)
        self._add_button(frame_buttons, "Grafico llegadas\npor hora", "light yellow", self.plot_arrivals, 2)
        self._add_button(frame_buttons, "Grafico llegadas\npor aerolinea", "light yellow", self.plot_airlines, 3)
        self._add_button(frame_buttons, "Grafico llegadas\nSchengen", "light yellow", self.plot_flights_type, 4)
        self._add_button(frame_buttons, "Mapa trayectorias\n(Interfaz)", "light blue", self.map_flights_in_canvas, 5)
        self._add_button(frame_buttons, "Mapa trayectorias\n(Google Earth)", "light blue", self.map_flights_google, 6)
        self._add_button(frame_buttons, "Mapa trayectorias\n(>2000km)\n(Interfaz)", "light blue", self.map_long_distance_in_canvas, 7)
        self._add_button(frame_buttons, "Mapa trayectorias\n(>2000km)\n(Google Earth)", "light blue", self.map_long_distance_google, 8)

        frame_text = tk.LabelFrame(self.root, text="Vuelos")
        frame_text.grid(row=0, column=2, padx=5, pady=5, sticky="nsew")
        frame_text.rowconfigure(0, weight=0)
        frame_text.rowconfigure(1, weight=1)
        frame_text.columnconfigure(0, weight=1)

        self.flights_text_box = customtkinter.CTkTextbox(
            frame_text,
            text_color="Black",
            fg_color="White",
            activate_scrollbars=True,
            font=("Consolas", 11),
            wrap="none",
        )
        self.flights_text_box.grid(row=1, column=0, padx=5, pady=5, sticky="nsew")
        self._register_textbox(self.flights_text_box)
        self.flight_search_entry = self._build_search_bar(frame_text, self.flights_text_box, row=0)

    def _search_textbox(self, text_box, query):
        """Busca texto dentro de una caja y resalta las filas que coinciden."""

        query = query.strip().upper()
        text_box.tag_remove("search_highlight", "1.0", "end")
        if not query:
            return
        text_box.tag_config("search_highlight", background="#f5c518", foreground="black")
        content = text_box.get("1.0", "end")
        first_match = None
        for line_num, line in enumerate(content.splitlines(), start=1):
            tokens = line.split()
            if tokens and any(t.upper().startswith(query) for t in tokens[:2]):
                index = f"{line_num}.0"
                text_box.tag_add("search_highlight", index, f"{line_num}.end")
                if first_match is None:
                    first_match = index
        if first_match:
            text_box.see(first_match)

    def _build_search_bar(self, parent, text_box, row):
        """Crea una barra de busqueda asociada a una caja de texto concreta."""

        frame = tk.Frame(parent)
        frame.grid(row=row, column=0, padx=5, pady=(5, 0), sticky="nsew")
        frame.columnconfigure(0, weight=1)

        entry = tk.Entry(frame, bg="white", fg="black", insertbackground="black")
        entry.grid(row=0, column=0, padx=(0, 4), sticky="nsew")

        btn = tk.Button(
            frame, text="🔍", bg="white", fg="black",
            command=lambda: self._search_textbox(text_box, entry.get()),
        )
        btn.grid(row=0, column=1)
        self._button_colors[str(id(btn))] = "white"

        entry.bind("<Return>", lambda _e: self._search_textbox(text_box, entry.get()))
        return entry

    def _build_canvas_panel(self):
        """Crea el panel derecho donde se incrustan graficos y mapas."""

        self.canvas_frame = tk.LabelFrame(self.root, text="Graficos y mapas")
        self.canvas_frame.grid(row=0, column=3, rowspan=2, padx=5, pady=5, sticky="nsew")
        self.canvas_frame.configure(width=700)
        self.canvas_frame.grid_propagate(False)
        self.canvas_frame.rowconfigure(0, weight=1)
        self.canvas_frame.columnconfigure(0, weight=0)
        self.canvas_frame.columnconfigure(1, weight=1)

        self.placeholder_canvas = tk.Canvas(self.canvas_frame, bg="White")
        self.placeholder_canvas.grid(row=0, column=0, columnspan=2, padx=5, pady=5, sticky="nsew")

    def _build_barcelona_panel(self):
        """Crea controles de Barcelona y la caja de ocupacion de puertas.

        El desplegable de horas llama automaticamente a
        refresh_gate_occupancy_for_hour cada vez que cambia su valor.
        """

        frame_buttons = self._button_group("Barcelona", 2)
        self._add_button(frame_buttons, "Cargar Barcelona", "pink", self.load_barcelona, 0)
        self._add_button(frame_buttons, "Assignar puertas\n(solo llegadas del dia)\n[Estatico]", "pink", self.assign_gates_only_arrivals, 1)
        self._add_button(frame_buttons, "Cargar salidas y\nunir con llegadas\n(Asignación de\npuertas por horas)", "pink", self.load_departures, 2)
        self._add_button(frame_buttons, "Grafico ocupancia\npor horas", "light yellow", self.plot_day_occupancy, 3)
        self._add_button(frame_buttons, "Dashboard\nestadisticas", "light yellow", self.show_dashboard, 4)

        frame_gates = tk.LabelFrame(self.root, text="Ocupacion de puertas")
        frame_gates.grid(row=1, column=1, columnspan=2, padx=5, pady=5, sticky="nsew")
        frame_gates.rowconfigure(0, weight=0)
        frame_gates.rowconfigure(1, weight=1)
        frame_gates.columnconfigure(0, weight=1)

        self.hour_selector = customtkinter.CTkComboBox(
            frame_gates,
            values=HOURS,
            command=self.refresh_gate_occupancy_for_hour,
            fg_color="white",
            button_color="#d0d0d0",
            text_color="black",
        )

        self.hour_selector.set("0:00")
        self.hour_selector.grid(row=0, column=0, padx=5, pady=5, sticky="nsew")

        self.gate_occupancy_text_box = customtkinter.CTkTextbox(
            frame_gates,
            text_color="Black",
            fg_color="White",
            activate_scrollbars=True,
            font=("Consolas", 11),
            wrap="none",
        )
        self.gate_occupancy_text_box.grid(row=1, column=0, padx=5, pady=5, sticky="nsew")
        self._register_textbox(self.gate_occupancy_text_box)

    def _button_group(self, title, row):
        """Crea un LabelFrame para agrupar botones del menu lateral."""

        frame = tk.LabelFrame(self.button_space, text=title, background="white")
        frame.grid(row=row, column=0, padx=5, pady=5, sticky="nsew")
        frame.columnconfigure(0, weight=1)
        return frame

    def _add_button(self, parent, text, bg, command, row):
        """Crea un boton y lo enlaza con una funcion.

        command es el callback: Tkinter lo ejecuta automaticamente cuando el
        usuario pulsa el boton.
        """

        button = tk.Button(
            parent,
            text=text,
            bg=bg,
            fg="black",
            command=command,
        )
        button.grid(row=row, column=0, padx=5, pady=5, sticky="nsew")
        self._button_colors[str(id(button))] = bg
        self._attach_tooltip(button, self._tooltip_for_button(text))
        return button

    def _register_textbox(self, text_box):
        """Guarda una caja de texto para repintarla al cambiar de tema."""

        self._themed_textboxes.append(text_box)

    def _attach_tooltip(self, widget, text):
        """Asocia eventos de raton para mostrar y ocultar una ayuda flotante."""

        if not text:
            return
        widget.bind("<Enter>", lambda _event: self._show_tooltip(widget, text))
        widget.bind("<Leave>", lambda _event: self._hide_tooltip())
        widget.bind("<ButtonPress>", lambda _event: self._hide_tooltip())

    def _show_tooltip(self, widget, text):
        """Crea una ventana flotante pequena con la descripcion del boton."""

        self._hide_tooltip()
        theme = TOOLTIP_DARK if self.dark_mode else TOOLTIP_LIGHT
        tooltip = tk.Toplevel(widget)
        tooltip.wm_overrideredirect(True)
        tooltip.configure(bg=theme["border"])

        label = tk.Label(
            tooltip,
            text=text,
            justify="left",
            bg=theme["bg"],
            fg=theme["fg"],
            padx=8,
            pady=5,
            wraplength=240,
            font=("Segoe UI", 9),
        )
        label.pack(padx=1, pady=1)

        x = widget.winfo_rootx() + widget.winfo_width() + 8
        y = widget.winfo_rooty() + 4
        tooltip.wm_geometry(f"+{x}+{y}")
        self._tooltip_window = tooltip

    def _hide_tooltip(self):
        """Destruye el tooltip activo para que no se quede en pantalla."""

        if self._tooltip_window is not None:
            self._tooltip_window.destroy()
            self._tooltip_window = None

    def _tooltip_for_button(self, text):
        """Traduce el texto de un boton en una descripción para el tooltip."""

        normalized = " ".join(text.lower().split())
        tooltips = [
            ("cargar aeropuertos",
             "Cargar el fichero Airports.txt y mostrar la información de los aeropuertos guardados."),
            ("anadir aeropuerto", "Añadir manualmente un aeropuerto con código ICAO, latitud y longitud."),
            ("eliminar aeropuerto", "Eliminar de la lista el aeropuerto indicado por código ICAO."),
            ("assignar aeropuertos schengen", "Marcar cada aeropuerto como Schengen o no Schengen."),
            ("guardar aeropuertos schengen", "Guardar en un fichero los aeropuertos Schengen cargados."),
            ("grafico aeropuertos schengen", "Dibujar el resumen de aeropuertos Schengen y no Schengen."),
            ("mapa de aeropuertos (interfaz)",
             "Mostrar los aeropuertos en el mapa dentro de la interfaz. (Amarillo -> Schengen / Rojo -> No Schengen)"),
            ("mapa de aeropuertos (google earth)",
             "Generar un fichero KML y abrir el mapa de aeropuertos en Google Earth."),
            ("cargar llegadas", "Cargar Arrivals.txt y mostrar las llegadas del dia."),
            ("guardar llegadas", "Guardar las llegadas cargadas en llegadas.txt."),
            ("grafico llegadas por hora", "Dibujar cuántas llegadas hay en cada franja horaria."),
            ("grafico llegadas por aerolinea", "Dibujar llegadas por aerolínea con selector de filtro."),
            ("grafico llegadas schengen", "Comparar vuelos procedentes de zona Schengen y no Schengen."),
            ("mapa trayectorias (interfaz)", "Mostrar las rutas de llegada dentro de la interfaz."),
            ("mapa trayectorias (google earth)", "Generar un fichero KML de trayectorias y abrirlo en Google Earth."),
            ("mapa trayectorias (>2000km) (interfaz)", "Mostrar solo rutas de más de 2000 km dentro de la interfaz."),
            ("mapa trayectorias (>2000km) (google earth)", "Abrir en Google Earth las rutas de más de 2000 km."),
            ("cargar barcelona", "Cargar Terminals.txt y construir la estructura de terminales y puertas."),
            ("assignar puertas (solo llegadas del dia) [estatico]",
             "Asignar puertas a llegadas sin tener en cuenta horas ni salidas."),
            ("cargar salidas y unir con llegadas",
             "Cargar Departures.txt, fusionando salidas y llegadas y calculando ocupación por horas."),
            ("grafico ocupancia por horas", "Dibujar ocupación de T1/T2 y vuelos sin asignar por hora."),
            ("dashboard estadisticas", "Mostrar seis tarjetas con métricas principales del dia."),
            ("modo oscuro", "Cambiar a modo oscuro."),
            ("modo claro", "Volver al modo claro."),
        ]
        for key, tooltip in tooltips:
            if key in normalized:
                return tooltip
        return "Ejecuta esta accion de la interfaz."

    # ------------------------------------------------------------------
    # Funciones pequeñas usadas por muchos botones
    # ------------------------------------------------------------------
    @contextmanager
    def _working_directory_for(self, filename):
        """Ejecuta temporalmente codigo desde la carpeta de un archivo.

        Algunos modulos del proyecto esperan encontrar ficheros auxiliares en
        la carpeta actual. Este context manager cambia de carpeta solo mientras
        se ejecuta el bloque y luego vuelve a la carpeta anterior.
        """

        previous = os.getcwd()
        folder = os.path.dirname(os.path.abspath(filename))
        os.chdir(folder)
        try:
            yield
        finally:
            os.chdir(previous)

    def _ask_file(self, title="Selecciona un archivo"):
        """Abre el selector de archivos empezando en la carpeta del proyecto."""

        return filedialog.askopenfilename(title=title, initialdir=self.project_dir)

    def _set_text(self, text_box, text):
        """Reemplaza todo el contenido de una caja de texto."""

        text_box.delete("1.0", "end")
        text_box.insert("end", text)

    def _set_rich_text(self, text_box, lines, bold_prefixes=None):
        """Escribe varias lineas y aplica negrita a titulos/cabeceras."""

        bold_prefixes = tuple(bold_prefixes or [])
        text_box.delete("1.0", "end")
        self._configure_text_tags(text_box)

        for line in lines:
            tags = self._tags_for_line(line, bold_prefixes)
            if tags:
                text_box.insert("end", line + "\n", tuple(tags))
            else:
                text_box.insert("end", line + "\n")

    def _configure_text_tags(self, text_box):
        """Define estilos reutilizables para las cajas de texto.

        Las tags de Tkinter permiten aplicar formato solo a algunas lineas:
        aqui se usan para cabeceras en negrita y colores de saturacion.
        """

        try:
            if not hasattr(self, "_bold_text_font"):
                base_font = tkfont.nametofont("TkDefaultFont")
                self._bold_text_font = base_font.copy()
                self._bold_text_font.configure(weight="bold")
            text_box.tag_config("bold", font=self._bold_text_font)
            text_box.tag_config("status_green", foreground="#2e9d45")
            text_box.tag_config("status_orange", foreground="#f39c12")
            text_box.tag_config("status_red", foreground="#e74c3c")
        except Exception:
            pass

    def _tags_for_line(self, line, bold_prefixes):
        """Decide que estilos aplicar a una linea concreta."""

        tags = []
        if line.startswith(bold_prefixes):
            tags.append("bold")
        if "[" in line and "%" in line:
            if "🚨" in line:
                tags.append("status_red")
            elif "⚠️" in line:
                tags.append("status_orange")
            elif "✅" in line:
                tags.append("status_green")
        return tags

    def _clear_canvas(self):
        """Vacia el panel derecho antes de dibujar un nuevo grafico o mapa."""

        for widget in self.canvas_frame.winfo_children():
            widget.destroy()
        self.map_images = []

    def _show_error(self, text):
        """Muestra un mensaje de error sin cerrar el programa."""

        messagebox.showinfo("Error", text)

    def _show_info(self, text):
        """Muestra un mensaje informativo al usuario."""

        messagebox.showinfo("Informacion", text)

    def _invalidate_hourly_data(self):
        """Borra snapshots horarios cuando cambian los datos de entrada."""

        self.state.hourly_snapshots = {}

    # ------------------------------------------------------------------
    # Airport actions: callbacks de los botones de aeropuertos
    # ------------------------------------------------------------------
    def load_airports(self):
        """Carga Airports.txt y refresca la caja de aeropuertos."""

        filename = self._ask_file()
        if not filename:
            return
        try:
            self.state.airports = LoadAirports(filename)
            self.refresh_airports()
        except Exception as exc:
            self._show_error(f"No se han podido cargar los aeropuertos:\n{exc}")

    def add_airport(self):
        """Pide datos en un dialogo y anade un aeropuerto a la lista."""

        dialog = AirportDataDialog(self.root)
        if not dialog.icao:
            return
        airport = Airport(dialog.icao, dialog.latitude, dialog.longitude)
        AddAirport(self.state.airports, airport)
        self.refresh_airports()

    def delete_airport(self):
        """Pide un ICAO y elimina ese aeropuerto si existe."""

        dialog = IcaoDialog(self.root)
        if not dialog.icao:
            return
        RemoveAirport(self.state.airports, dialog.icao)
        self.refresh_airports()

    def set_schengen(self):
        """Calcula y guarda en cada aeropuerto si pertenece al espacio Schengen."""

        if not self.state.airports:
            self._show_error("Carga aeropuertos antes de asignar Schengen.")
            return
        for airport in self.state.airports:
            SetSchengen(airport)
        self.refresh_airports()
        self._show_info("Atributo Schengen actualizado para todos los aeropuertos.")

    def save_schengen_airports(self):
        """Guarda en disco la lista de aeropuertos marcados como Schengen."""

        if not self.state.airports:
            self._show_error("No hay aeropuertos cargados.")
            return
        SaveSchengenAirports(self.state.airports, "schengen.txt")
        self._show_info("Los aeropuertos Schengen se han guardado correctamente.")

    def refresh_airports(self):
        """Redibuja la caja de aeropuertos a partir de self.state.airports."""

        lines = []
        for airport in self.state.airports:
            lat, lon = FormatDecimals(airport.latitude, airport.longitude)
            lines.append(f"{airport.icao} {lat} {lon}")
        self._set_text(self.airports_text_box, "\n".join(lines))

    def plot_airports(self):
        """Muestra en el panel derecho un grafico Schengen vs no Schengen."""

        if not self.state.airports:
            self._show_error("Carga aeropuertos antes de dibujar el grafico.")
            return
        self._clear_canvas()
        fig, ax = pyplot.subplots()
        schengen, not_schengen = PlotAirports(self.state.airports)
        ax.bar(["Schengen", "No Schengen"], [schengen, not_schengen], color=["#037ef3", "#f85a40"])
        ax.set_title("Aeropuertos Schengen")
        self._draw_figure(fig)

    def map_airports_in_canvas(self):
        """Dibuja los aeropuertos dentro de la interfaz usando tkintermapview."""

        if not self.state.airports:
            self._show_error("Carga aeropuertos antes de mostrar el mapa.")
            return
        self._clear_canvas()
        map_widget = tkintermapview.TkinterMapView(self.canvas_frame)
        map_widget.grid(row=0, column=0, columnspan=2, padx=5, pady=5, sticky="nsew")
        map_widget.set_position(0, 0)
        map_widget.set_zoom(2)

        yellow_icon = self._make_dot_icon("yellow", radius=4)
        red_icon = self._make_dot_icon("red", radius=4)
        self.map_images.extend([yellow_icon, red_icon])

        for airport in self.state.airports:
            icon = yellow_icon if IsSchengenAirport(airport.icao) else red_icon
            map_widget.set_marker(
                airport.latitude,
                airport.longitude,
                text=airport.icao,
                icon=icon,
                icon_anchor="center",
                text_color="black",
                font="Arial 7",
            )

    def map_airports_google(self):
        """Genera el mapa externo de aeropuertos con la funcion antigua MapAirports."""

        if not self.state.airports:
            self._show_error("Carga aeropuertos antes de abrir Google Earth.")
            return
        try:
            MapAirports(self.state.airports)
        except Exception as exc:
            self._show_error(f"No se ha podido crear el mapa:\n{exc}")

    # ------------------------------------------------------------------
    # Flight actions: carga, visualizacion, graficos y mapas de vuelos
    # ------------------------------------------------------------------
    def load_arrivals(self):
        """Carga Arrivals.txt y, si ya hay salidas, reconstruye movimientos."""

        filename = self._ask_file()
        if not filename:
            return
        try:
            self.state.arrivals = LoadArrivals(filename)
            self._rebuild_movements_if_possible()
            self.refresh_flights()
        except Exception as exc:
            self._show_error(f"No se han podido cargar las llegadas:\n{exc}")

    def load_departures(self):
        """Carga Departures.txt, fusiona llegadas/salidas y recalcula ocupacion."""

        filename = self._ask_file()
        if not filename:
            return
        try:
            self.state.departures = LoadDepartures(filename)
            self._rebuild_movements_if_possible()
            self.refresh_flights()
            if self.state.terminal_file and self.state.aircrafts:
                self.ensure_hourly_snapshots(show_errors=False)
                self.refresh_gate_occupancy_for_hour()
        except Exception as exc:
            self._show_error(f"No se han podido cargar las salidas:\n{exc}")

    def _rebuild_movements_if_possible(self):
        """Crea aircrafts combinados solo cuando hay llegadas y salidas."""

        self._invalidate_hourly_data()
        if self.state.arrivals and self.state.departures:
            self.state.aircrafts = MergeMovements(self.state.arrivals, self.state.departures)
        else:
            self.state.aircrafts = []

    def save_arrivals(self):
        """Guarda las llegadas cargadas en el fichero llegadas.txt."""

        if not self.state.arrivals:
            self._show_error("No hay llegadas cargadas.")
            return
        SaveFlights(self.state.arrivals, "llegadas.txt")
        self._show_info("Las llegadas se han guardado en 'llegadas.txt'.")

    def refresh_flights(self):
        """Actualiza la caja de vuelos con el mejor dato disponible.

        Prioridad: movimientos combinados, luego llegadas, luego salidas.
        """

        lines = []
        if self.state.aircrafts:
            lines.append(f"VUELOS COMBINADOS: {len(self.state.aircrafts)}")
            lines.append("AIRCRAFT AIRLINE ORIGEN LLEGADA DESTINO SALIDA")
            for aircraft in self.state.aircrafts:
                lines.append(self._format_aircraft(aircraft))
        elif self.state.arrivals:
            lines.append(f"LLEGADAS: {len(self.state.arrivals)}")
            lines.append("AIRCRAFT AIRLINE ORIGEN LLEGADA")
            for aircraft in self.state.arrivals:
                lines.append(f"{aircraft.id} {aircraft.airline} {aircraft.origin} {aircraft.landing_time}")
        elif self.state.departures:
            lines.append(f"SALIDAS: {len(self.state.departures)}")
            lines.append("AIRCRAFT AIRLINE DESTINO SALIDA")
            for aircraft in self.state.departures:
                lines.append(f"{aircraft.id} {aircraft.airline} {aircraft.destination} {aircraft.departure_time}")
        self._set_rich_text(
            self.flights_text_box,
            lines,
            bold_prefixes=(
                "VUELOS COMBINADOS:",
                "LLEGADAS:",
                "SALIDAS:",
                "AIRCRAFT ",
            ),
        )

    def plot_arrivals(self):
        """Dibuja un grafico de barras con llegadas por hora."""

        if not self.state.arrivals:
            self._show_error("Carga llegadas antes de dibujar el grafico.")
            return
        self._clear_canvas()
        fig, ax = pyplot.subplots()
        hours, frequencies = PlotArrivals(self.state.arrivals)
        ax.bar(hours, frequencies, color="#037ef3")
        ax.set_title("Llegadas por hora")
        ax.set_xlabel("Franjas horarias")
        ax.set_ylabel("Llegadas")
        ax.set_xticks(hours)
        ax.tick_params(axis="x", labelsize=7)
        ax.grid(linewidth=0.25)
        self._draw_figure(fig)

    def plot_airlines(self, filtered_airlines=None):
        """Dibuja llegadas por aerolinea y permite filtrar aerolineas."""

        if not self.state.arrivals:
            self._show_error("Carga llegadas antes de dibujar el grafico.")
            return
        self._clear_canvas()
        all_airlines, all_counts = PlotAirlines(self.state.arrivals)

        if filtered_airlines is None:
            airlines = list(all_airlines)
            counts = list(all_counts)
        else:
            selected = set(filtered_airlines)
            pairs = [(airline, count) for airline, count in zip(all_airlines, all_counts) if airline in selected]
            airlines = [airline for airline, _count in pairs]
            counts = [count for _airline, count in pairs]

        fig, ax = pyplot.subplots()
        ax.bar(airlines, counts, color="#037ef3")
        ax.set_title("Llegadas por aerolinea")
        ax.tick_params(axis="x", rotation=45)
        ax.grid(linewidth=0.25)

        self._build_airline_filter(all_airlines, all_counts, filtered_airlines)
        self._draw_figure(fig, column=1)

    def _build_airline_filter(self, airlines, counts, filtered_airlines):
        """Construye el selector de aerolineas que acompaña al gráfico."""

        frame_bg = "#2b2b2b" if self.dark_mode else "white"
        frame_fg = "white" if self.dark_mode else "black"
        frame = tk.LabelFrame(self.canvas_frame, text="Selector de aerolineas", bg=frame_bg, fg=frame_fg)
        frame.grid(row=0, column=0, padx=5, pady=5, sticky="nsew")
        frame.rowconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)

        scroll_bg = "black" if self.dark_mode else "white"
        scroll = customtkinter.CTkScrollableFrame(frame, fg_color=scroll_bg, width=120)
        scroll.grid(row=0, column=0, padx=5, pady=5, sticky="nsew")

        selected_set = set(airlines) if filtered_airlines is None else set(filtered_airlines)
        all_var = tk.BooleanVar(value=(filtered_airlines is None))
        airline_vars = {}

        def on_all_toggle():
            for var in airline_vars.values():
                var.set(all_var.get())

        def on_airline_toggle():
            all_var.set(all(var.get() for var in airline_vars.values()))

        check_fg = "white" if self.dark_mode else "black"
        customtkinter.CTkCheckBox(
            scroll,
            text="Todas",
            text_color=check_fg,
            variable=all_var,
            onvalue=True,
            offvalue=False,
            command=on_all_toggle,
        ).grid(row=0, column=0, padx=5, pady=5, sticky="nsew")

        for row, airline in enumerate(airlines, start=1):
            var = tk.BooleanVar(value=(airline in selected_set))
            airline_vars[airline] = var
            check_fg = "white" if self.dark_mode else "black"
            customtkinter.CTkCheckBox(
                scroll,
                text=airline,
                text_color=check_fg,
                variable=var,
                onvalue=True,
                offvalue=False,
                command=on_airline_toggle,
            ).grid(row=row, column=0, padx=5, pady=5, sticky="nsew")

        def update_plot():
            selected = [airline for airline, var in airline_vars.items() if var.get()]
            self.plot_airlines(filtered_airlines=selected)

        def show_top_10():
            pairs = sorted(zip(airlines, counts), key=lambda item: item[1], reverse=True)
            self.plot_airlines(filtered_airlines=[airline for airline, _count in pairs[:10]])

        btn_bg = "#3c3c3c" if self.dark_mode else "white"
        btn_fg = "white" if self.dark_mode else "black"

        btn_update = tk.Button(frame, text="Actualizar grafico", bg=btn_bg, fg=btn_fg, command=update_plot)
        btn_update.grid(row=1, column=0, padx=5, pady=5, sticky="nsew")
        self._button_colors[str(id(btn_update))] = "white"  # original light-mode colour

        btn_top10 = tk.Button(frame, text="10 aerolineas con mas llegadas", bg=btn_bg, fg=btn_fg, command=show_top_10)
        btn_top10.grid(row=2, column=0, padx=5, pady=5, sticky="nsew")
        self._button_colors[str(id(btn_top10))] = "white"

    def plot_flights_type(self):
        """Compara vuelos Schengen y no Schengen en un grafico."""

        if not self.state.arrivals:
            self._show_error("Carga llegadas antes de dibujar el grafico.")
            return
        self._clear_canvas()
        fig, ax = pyplot.subplots()
        schengen, not_schengen = PlotFlightsType(self.state.arrivals)
        ax.bar(["Schengen", "No Schengen"], [schengen, not_schengen], color=["#037ef3", "#f85a40"])
        ax.set_title("Procedencia de los vuelos")
        self._draw_figure(fig)

    def map_flights_in_canvas(self, flights=None):
        """Dibuja trayectorias hacia LEBL dentro del panel de la interfaz."""

        flights = self.state.arrivals if flights is None else flights
        if not flights:
            self._show_error("Carga llegadas antes de mostrar trayectorias.")
            return
        if not self.state.airports:
            self._show_error("Carga aeropuertos antes de mostrar trayectorias.")
            return

        self._clear_canvas()
        map_widget = tkintermapview.TkinterMapView(self.canvas_frame)
        map_widget.grid(row=0, column=0, columnspan=2, padx=5, pady=5, sticky="nsew")
        map_widget.set_position(0, 0)
        map_widget.set_zoom(2)

        yellow_icon = self._make_dot_icon("yellow", radius=2)
        red_icon = self._make_dot_icon("red", radius=2)
        self.map_images.extend([yellow_icon, red_icon])

        map_widget.set_marker(
            41.1749,
            2.0442,
            text="LEBL",
            icon=yellow_icon,
            icon_anchor="center",
            text_color="black",
            font="Arial 7",
        )

        missing = 0
        for aircraft in flights:
            origin_airport = GetAirport(self.state.airports, aircraft.origin)
            if origin_airport is None:
                missing += 1
                continue

            if IsSchengenAirport(aircraft.origin):
                color = "yellow"
                icon = yellow_icon
            else:
                color = "red"
                icon = red_icon

            map_widget.set_path(
                [(origin_airport.latitude, origin_airport.longitude), (41.1749, 2.0442)],
                color=color,
                width=2,
            )
            map_widget.set_marker(
                origin_airport.latitude,
                origin_airport.longitude,
                text=origin_airport.icao,
                icon=icon,
                icon_anchor="center",
                text_color="black",
                font="Arial 7",
            )

        if missing:
            self._show_info(f"No se ha encontrado informacion de {missing} aeropuertos.")

    def map_flights_google(self):
        """Genera el KML de trayectorias para abrirlo fuera de la interfaz."""

        if not self.state.arrivals:
            self._show_error("Carga llegadas antes de abrir Google Earth.")
            return
        if not self.state.airports:
            self._show_error("Carga aeropuertos antes de abrir Google Earth.")
            return
        try:
            MapFlights(self.state.arrivals, self.state.airports)
        except Exception as exc:
            self._show_error(f"No se ha podido crear el mapa:\n{exc}")

    def map_long_distance_in_canvas(self):
        """Filtra vuelos de mas de 2000 km y los dibuja en la interfaz."""

        flights = self._long_distance_flights()
        if flights is not None:
            self.map_flights_in_canvas(flights)

    def map_long_distance_google(self):
        """Filtra vuelos de mas de 2000 km y genera su mapa externo."""

        flights = self._long_distance_flights()
        if flights is None:
            return
        try:
            MapFlights(flights, self.state.airports)
        except Exception as exc:
            self._show_error(f"No se ha podido crear el mapa:\n{exc}")

    def _long_distance_flights(self):
        """Devuelve las llegadas de larga distancia tras validar datos necesarios."""

        if not self.state.arrivals:
            self._show_error("Carga llegadas antes de filtrar vuelos.")
            return None
        if not self.state.airports:
            self._show_error("Carga aeropuertos antes de filtrar vuelos.")
            return None
        return LongDistanceArrivals(self.state.arrivals, self.state.airports)

    # ------------------------------------------------------------------
    # Barcelona / gate actions: carga de terminales y ocupacion de puertas
    # ------------------------------------------------------------------
    def load_barcelona(self):
        """Carga Terminals.txt y construye la estructura de terminales/puertas."""

        filename = self._ask_file()
        if not filename:
            return
        try:
            self.state.terminal_file = filename
            self.state.bcn = self._load_barcelona_structure()
            self._invalidate_hourly_data()
            self.refresh_gate_occupancy_static("Estado actual de puertas")
        except Exception as exc:
            self._show_error(f"No se ha podido cargar Barcelona:\n{exc}")

    def assign_gates_only_arrivals(self):
        """Asigna puertas de forma estatica solo con las llegadas del dia.

        Esta opcion reproduce el comportamiento mas simple del proyecto: no
        simula salidas ni libera puertas por hora.
        """

        if not self.state.arrivals:
            self._show_error("Carga llegadas antes de asignar puertas.")
            return
        if not self.state.terminal_file:
            self._show_error("Carga Barcelona antes de asignar puertas.")
            return
        self.state.bcn = self._load_barcelona_structure()
        for aircraft in list(self.state.arrivals):
            AssignGate(self.state.bcn, aircraft)
        self._invalidate_hourly_data()
        self.refresh_gate_occupancy_static("Puertas asignadas solo con llegadas del dia")

    def assign_gates_by_hour(self):
        """Calcula snapshots horarios y muestra la hora seleccionada."""

        if self.ensure_hourly_snapshots(show_errors=True):
            self.refresh_gate_occupancy_for_hour()

    def refresh_gate_occupancy_static(self, title):
        """Muestra la ocupacion actual de puertas sin simulacion por horas."""

        if self.state.bcn is None:
            self._set_text(self.gate_occupancy_text_box, "Carga Barcelona para ver la ocupacion de puertas.")
            return

        rows = GateOccupancy(self.state.bcn)
        occupied_ids = {}
        for _gate_name, status, aircraft_id in rows:
            if status == "Ocupado" and aircraft_id:
                occupied_ids[aircraft_id] = occupied_ids.get(aircraft_id, 0) + 1

        unassigned = []
        for aircraft in self.state.arrivals:
            if occupied_ids.get(aircraft.id, 0) > 0:
                occupied_ids[aircraft.id] -= 1
            else:
                unassigned.append(aircraft)

        lines = [title, "", "GATE ESTADO VUELO"]
        for gate_name, status, aircraft_id in rows:
            lines.append(f"{gate_name} {status} {aircraft_id}")

        if self.state.arrivals:
            lines.extend(["", "VUELOS SIN ASIGNAR"])
            lines.append("AIRCRAFT AIRLINE ORIGEN LLEGADA DESTINO SALIDA")
            lines.extend(self._format_aircraft(aircraft) for aircraft in unassigned)

        self._set_rich_text(
            self.gate_occupancy_text_box,
            lines,
            bold_prefixes=(
                title,
                "GATE ",
                "VUELOS SIN ASIGNAR",
                "AIRCRAFT ",
            ),
        )

    def refresh_gate_occupancy_for_hour(self, _value=None):
        """Actualiza la caja de ocupacion al cambiar el desplegable de hora.

        Si los snapshots ya existen, los reutiliza. Si no existen pero ya se
        han cargado llegadas, salidas y Barcelona, los calcula automaticamente.
        """

        hour = self.hour_selector.get() if hasattr(self, "hour_selector") else "0:00"

        if self.state.hourly_snapshots:
            snapshot = self.state.hourly_snapshots.get(hour)
            if snapshot:
                self._set_gate_occupancy_snapshot(snapshot)
                return

        if self.state.aircrafts and self.state.terminal_file:
            if self.ensure_hourly_snapshots(show_errors=False):
                snapshot = self.state.hourly_snapshots.get(hour)
                self._set_gate_occupancy_snapshot(snapshot)
                return

        if self.state.bcn is not None:
            self.refresh_gate_occupancy_static("Estado actual de puertas")
        else:
            self._set_text(
                self.gate_occupancy_text_box,
                "Carga Barcelona, llegadas y salidas para ver la ocupacion por hora.",
            )

    def _set_gate_occupancy_snapshot(self, snapshot):
        """Escribe en pantalla el resumen formateado de una hora concreta."""

        self._set_rich_text(
            self.gate_occupancy_text_box,
            self._format_hourly_snapshot(snapshot),
            bold_prefixes=(
                "Hora seleccionada:",
                "RESUMEN",
                "SATURACION",
                "T1 ocupadas:",
                "T2 ocupadas:",
                "Vuelos sin asignar:",
                "T1: [",
                "T2: [",
                "PUERTAS OCUPADAS",
                "GATE ",
                "VUELOS SIN ASIGNAR EN ESTA HORA",
                "AIRCRAFT ",
            ),
        )

    def plot_day_occupancy(self):
        """Dibuja barras por hora usando los snapshots calculados por la interfaz.

        No llama a PlotDayOccupancy de LEBL.py porque esta version necesita
        evitar mutaciones repetidas del aeropuerto y controlar vuelos no
        asignados por hora.
        """

        if not self.ensure_hourly_snapshots(show_errors=True):
            return

        self._clear_canvas()
        hours = list(range(24))
        first_snapshot = self.state.hourly_snapshots[HOURS[0]]
        terminal_names = list(first_snapshot["terminal_counts"].keys())

        fig, ax = pyplot.subplots()
        series_count = len(terminal_names) + 1
        width = 0.8 / series_count
        first_offset = -0.4 + width / 2

        colors = ["#037ef3", "#f85a40", "#7bc043", "#9367bc"]
        for index, terminal_name in enumerate(terminal_names):
            values = [
                self.state.hourly_snapshots[HOURS[hour]]["terminal_counts"].get(terminal_name, 0)
                for hour in hours
            ]
            shifted_hours = [hour + first_offset + index * width for hour in hours]
            ax.bar(shifted_hours, values, width=width, label=f"Ocupacion {terminal_name}", color=colors[index % len(colors)])

        unassigned_values = [
            len(self.state.hourly_snapshots[HOURS[hour]]["unassigned"])
            for hour in hours
        ]
        shifted_hours = [hour + first_offset + len(terminal_names) * width for hour in hours]
        ax.bar(shifted_hours, unassigned_values, width=width, label="Vuelos no asignados", color="yellow")

        ax.set_title("Ocupacion de terminales por horas")
        ax.set_xlabel("Hora")
        ax.set_ylabel("Cantidad")
        ax.set_xticks(hours)
        ax.tick_params(axis="x", labelsize=7)
        ax.grid(linewidth=0.25)
        ax.legend()
        self._draw_figure(fig)

    def show_dashboard(self):
        """Muestra seis tarjetas con métricas principales del dia."""

        metrics = self._dashboard_metrics()
        if metrics is None:
            return

        self._clear_canvas()
        bg = "#2b2b2b" if self.dark_mode else "white"
        dashboard = tk.Frame(self.canvas_frame, bg=bg)
        dashboard.grid(row=0, column=0, columnspan=2, padx=14, pady=14, sticky="nsew")
        for row in range(2):
            dashboard.rowconfigure(row, weight=1)
        for column in range(3):
            dashboard.columnconfigure(column, weight=1)

        for index, metric in enumerate(metrics):
            self._add_dashboard_card(
                dashboard,
                metric["title"],
                metric["value"],
                metric["detail"],
                row=index // 3,
                column=index % 3,
            )

    def _add_dashboard_card(self, parent, title, value, detail, row, column):
        """Crea una tarjeta visual del dashboard."""

        dark = self.dark_mode
        card_bg = "#3c3c3c" if dark else "#f5f5f5"
        border = "#666666" if dark else "#cfcfcf"
        title_fg = "#cfd8dc" if dark else "#555555"
        value_fg = "white" if dark else "black"
        detail_fg = "#d0d0d0" if dark else "#666666"

        card = tk.Frame(parent, bg=card_bg, highlightbackground=border, highlightthickness=1)
        card.grid(row=row, column=column, padx=10, pady=10, sticky="nsew")
        card.rowconfigure(1, weight=1)
        card.columnconfigure(0, weight=1)

        tk.Label(
            card,
            text=title,
            bg=card_bg,
            fg=title_fg,
            font=("Segoe UI", 10, "bold"),
            anchor="w",
        ).grid(row=0, column=0, padx=14, pady=(12, 4), sticky="ew")
        tk.Label(
            card,
            text=value,
            bg=card_bg,
            fg=value_fg,
            font=("Segoe UI", 20, "bold"),
            anchor="center",
            wraplength=210,
        ).grid(row=1, column=0, padx=14, pady=4, sticky="nsew")
        tk.Label(
            card,
            text=detail,
            bg=card_bg,
            fg=detail_fg,
            font=("Segoe UI", 9),
            anchor="w",
            justify="left",
            wraplength=230,
        ).grid(row=2, column=0, padx=14, pady=(4, 12), sticky="ew")

    def _dashboard_metrics(self):
        """Calcula los valores que alimentan las tarjetas del dashboard."""

        movements = self.state.aircrafts or self.state.arrivals or self.state.departures
        if not movements:
            self._show_error("Carga llegadas y salidas antes de abrir el dashboard.")
            return None

        total_flights = len(movements)
        peak_hour, peak_hour_count = self._peak_arrival_hour(movements)
        top_airline, top_airline_count = self._top_airline(movements)
        schengen_percent, schengen_base = self._schengen_percent(movements)
        longest_value, longest_detail = self._longest_distance_flight(movements)
        peak_gate_value, peak_gate_detail = self._peak_gate_occupancy()

        return [
            {
                "title": "Total vuelos del dia",
                "value": str(total_flights),
                "detail": "Movimientos combinados si las salidas estan cargadas.",
            },
            {
                "title": "Hora punta",
                "value": peak_hour,
                "detail": f"{peak_hour_count} llegadas en esa franja.",
            },
            {
                "title": "Aerolinea mas activa",
                "value": top_airline,
                "detail": f"{top_airline_count} movimientos registrados.",
            },
            {
                "title": "% vuelos Schengen",
                "value": f"{schengen_percent}%",
                "detail": f"Calculado sobre {schengen_base} vuelos con aeropuerto conocido.",
            },
            {
                "title": "Vuelo mayor distancia",
                "value": longest_value,
                "detail": longest_detail,
            },
            {
                "title": "Maxima ocupacion",
                "value": peak_gate_value,
                "detail": peak_gate_detail,
            },
        ]

    def _peak_arrival_hour(self, movements):
        """Calcula la hora con mas llegadas entre los movimientos disponibles."""

        counts = Counter()
        for aircraft in movements:
            if aircraft.landing_time:
                hour = int(aircraft.landing_time.split(":")[0])
                counts[f"{hour}:00"] += 1
        if not counts:
            return "Sin datos", 0
        return max(counts.items(), key=lambda item: item[1])

    def _top_airline(self, movements):
        """Devuelve la aerolinea que mas aparece en los movimientos."""

        counts = Counter(aircraft.airline for aircraft in movements if aircraft.airline)
        if not counts:
            return "Sin datos", 0
        return max(counts.items(), key=lambda item: item[1])

    def _schengen_percent(self, movements):
        """Calcula el porcentaje de movimientos asociados a aeropuertos Schengen."""

        total = 0
        schengen = 0
        for aircraft in movements:
            airport_code = aircraft.origin or aircraft.destination
            if not airport_code:
                continue
            total += 1
            if IsSchengenAirport(airport_code):
                schengen += 1
        if total == 0:
            return 0, 0
        return round((schengen / total) * 100), total

    def _longest_distance_flight(self, movements):
        """Busca el vuelo con mayor distancia usando las coordenadas de Airports.txt."""

        if not self.state.airports:
            return "Sin datos", "Carga Airports.txt para calcular distancias."

        longest = None
        for aircraft in movements:
            airport_code = aircraft.origin or aircraft.destination
            if not airport_code:
                continue
            airport = GetAirport(self.state.airports, airport_code)
            if airport is None:
                continue
            distance = HarvesineDistance(airport)
            if longest is None or distance > longest[0]:
                longest = (distance, aircraft, airport_code)

        if longest is None:
            return "Sin datos", "No se encontro informacion de coordenadas."

        distance, aircraft, airport_code = longest
        return f"{round(distance)} km", f"{aircraft.id} - {airport_code} ({aircraft.airline})"

    def _peak_gate_occupancy(self):
        """Busca la hora con mas puertas ocupadas entre todos los snapshots."""

        if not self.state.hourly_snapshots:
            self.ensure_hourly_snapshots(show_errors=False)
        if not self.state.hourly_snapshots:
            return "Sin datos", "Carga Barcelona, llegadas y salidas."

        best_hour = None
        best_total = -1
        best_counts = {}
        for hour, snapshot in self.state.hourly_snapshots.items():
            total = sum(snapshot["terminal_counts"].values())
            if total > best_total:
                best_hour = hour
                best_total = total
                best_counts = snapshot["terminal_counts"]

        terminal_detail = ", ".join(f"{name}: {count}" for name, count in best_counts.items())
        return best_hour, f"{best_total} puertas ocupadas ({terminal_detail})."

    # ------------------------------------------------------------------
    # Correct hourly simulation used by the clean interface
    #
    # Un snapshot es una fotografia de la ocupacion en una hora concreta:
    # contiene puertas, resumen por terminal, capacidad y vuelos sin asignar.
    # Se calcula con una copia limpia de Barcelona para no alterar datos previos.
    # ------------------------------------------------------------------
    def ensure_hourly_snapshots(self, show_errors):
        """Comprueba datos necesarios y crea snapshots horarios si faltan."""

        if not self.state.terminal_file:
            if show_errors:
                self._show_error("Carga Barcelona antes de calcular ocupacion por horas.")
            return False
        if not self.state.arrivals:
            if show_errors:
                self._show_error("Carga llegadas antes de calcular ocupacion por horas.")
            return False
        if not self.state.departures:
            if show_errors:
                self._show_error("Carga salidas antes de calcular ocupacion por horas.")
            return False
        if not self.state.aircrafts:
            self._rebuild_movements_if_possible()
        if not self.state.aircrafts:
            if show_errors:
                self._show_error("No se han podido unir llegadas y salidas.")
            return False

        if not self.state.hourly_snapshots:
            self.state.hourly_snapshots = self._build_hourly_snapshots(self.state.aircrafts)
        return True

    def _build_hourly_snapshots(self, aircrafts):
        """Simula la ocupacion de puertas desde 0:00 hasta 23:00.

        Los sets freed_departures y assigned_arrivals hacen que cada movimiento
        se procese solo una vez. Se usa el indice del movimiento, no solo la
        matricula, porque una misma aeronave puede aparecer en mas de una fila.
        """

        simulation_bcn = self._load_barcelona_structure()
        freed_departures = set()
        assigned_arrivals = set()

        for index, aircraft in enumerate(aircrafts):
            if aircraft.landing_time == "" and aircraft.departure_time != "":
                self._assign_aircraft_to_gate(simulation_bcn, aircraft, index)

        snapshots = {}
        for hour in range(24):
            start = hour * 60
            end = start + 60
            hour_label = f"{hour}:00"

            for index, aircraft in enumerate(aircrafts):
                departure = self._time_to_minutes(aircraft.departure_time)
                if departure != -1 and departure < start and index not in freed_departures:
                    self._free_movement_gate(simulation_bcn, index)
                    freed_departures.add(index)

            unassigned = []
            for index, aircraft in enumerate(aircrafts):
                landing = self._time_to_minutes(aircraft.landing_time)
                if landing != -1 and start <= landing < end and index not in assigned_arrivals:
                    if not self._assign_aircraft_to_gate(simulation_bcn, aircraft, index):
                        unassigned.append(aircraft)
                    assigned_arrivals.add(index)

            snapshots[hour_label] = {
                "hour": hour_label,
                "terminal_counts": self._terminal_counts(simulation_bcn),
                "terminal_capacities": self._terminal_capacities(simulation_bcn),
                "gates": self._gate_rows(simulation_bcn),
                "unassigned": list(unassigned),
            }

        return snapshots

    def _load_barcelona_structure(self):
        """Carga la estructura de Barcelona desde el fichero Terminals.txt."""

        with self._working_directory_for(self.state.terminal_file):
            return LoadAirportStructure(self.state.terminal_file)

    def _assign_aircraft_to_gate(self, bcn, aircraft, movement_index):
        """Busca una puerta compatible y asigna ahi el avion.

        La compatibilidad depende de la terminal de la aerolinea y de si el
        vuelo es Schengen o no Schengen. clean_movement_index permite liberar
        exactamente este movimiento mas tarde.
        """

        terminal_name = SearchTerminal(bcn, aircraft.airline)
        if terminal_name == "":
            return False

        terminal = None
        for candidate in bcn.terminals:
            if candidate.name == terminal_name:
                terminal = candidate
                break
        if terminal is None:
            return False

        if aircraft.origin:
            needs_schengen = IsSchengenAirport(aircraft.origin)
        elif aircraft.destination:
            needs_schengen = IsSchengenAirport(aircraft.destination)
        else:
            return False

        for area in terminal.boardingAreas:
            if area.isSchengen != needs_schengen:
                continue
            for gate in area.gates:
                if not gate.occupancy:
                    gate.occupancy = True
                    gate.aircraft_id = aircraft.id
                    gate.clean_movement_index = movement_index
                    return True
        return False

    def _free_movement_gate(self, bcn, movement_index):
        """Libera la puerta ocupada por un movimiento concreto."""

        for terminal in bcn.terminals:
            for area in terminal.boardingAreas:
                for gate in area.gates:
                    if getattr(gate, "clean_movement_index", None) == movement_index:
                        gate.occupancy = False
                        gate.aircraft_id = ""
                        gate.clean_movement_index = None
                        return True
        return False

    def _terminal_counts(self, bcn):
        """Cuenta cuantas puertas ocupadas hay en cada terminal."""

        counts = {}
        for terminal in bcn.terminals:
            occupied = 0
            for area in terminal.boardingAreas:
                for gate in area.gates:
                    if gate.occupancy:
                        occupied += 1
            counts[terminal.name] = occupied
        return counts

    def _terminal_capacities(self, bcn):
        """Cuenta cuantas puertas totales tiene cada terminal."""

        capacities = {}
        for terminal in bcn.terminals:
            capacity = 0
            for area in terminal.boardingAreas:
                capacity += len(area.gates)
            capacities[terminal.name] = capacity
        return capacities

    def _gate_rows(self, bcn):
        """Convierte todas las puertas en filas simples para mostrar en pantalla."""

        rows = []
        for terminal in bcn.terminals:
            for area in terminal.boardingAreas:
                for gate in area.gates:
                    status = "Ocupado" if gate.occupancy else "Libre"
                    rows.append((gate.name, status, gate.aircraft_id))
        return rows

    def _format_hourly_snapshot(self, snapshot):
        """Convierte un snapshot horario en lineas legibles para el usuario."""

        if snapshot is None:
            return ["No hay datos para la hora seleccionada."]

        lines = [
            f"Hora seleccionada: {snapshot['hour']}",
            "",
            "RESUMEN",
        ]
        for terminal_name, count in snapshot["terminal_counts"].items():
            lines.append(f"{terminal_name} ocupadas: {count}")
        lines.append(f"Vuelos sin asignar: {len(snapshot['unassigned'])}")
        lines.extend(["", "SATURACION"])
        for terminal_name, count in snapshot["terminal_counts"].items():
            capacity = snapshot["terminal_capacities"].get(terminal_name, 0)
            lines.append(self._format_saturation_line(terminal_name, count, capacity))

        lines.extend(["", "PUERTAS OCUPADAS", "GATE VUELO"])
        occupied = [row for row in snapshot["gates"] if row[1] == "Ocupado"]
        if occupied:
            for gate_name, _status, aircraft_id in occupied:
                lines.append(f"{gate_name} {aircraft_id}")
        else:
            lines.append("(ninguna)")

        lines.extend(["", "VUELOS SIN ASIGNAR EN ESTA HORA"])
        if snapshot["unassigned"]:
            lines.append("AIRCRAFT AIRLINE ORIGEN LLEGADA DESTINO SALIDA")
            for aircraft in snapshot["unassigned"]:
                lines.append(self._format_aircraft(aircraft))
        else:
            lines.append("(ninguno)")

        return lines

    def _format_saturation_line(self, terminal_name, occupied, capacity):
        """Crea la barra de saturacion visual de una terminal."""

        if capacity <= 0:
            return f"{terminal_name}: [----------] 0% ✅"

        percent = round((occupied / capacity) * 100)
        filled = round((percent / 100) * SATURATION_BAR_LENGTH)
        filled = min(SATURATION_BAR_LENGTH, max(0, filled))
        empty = SATURATION_BAR_LENGTH - filled

        if percent >= 85:
            icon = "🚨"
        elif percent >= 60:
            icon = "⚠️"
        else:
            icon = "✅"

        bar = "█" * filled + "░" * empty
        return f"{terminal_name}: [{bar}] {percent}% {icon}"

    def _time_to_minutes(self, time_text):
        """Convierte 'HH:MM' a minutos desde medianoche; devuelve -1 si falta."""

        if not time_text:
            return -1
        hour, minute = time_text.split(":")
        return int(hour) * 60 + int(minute)

    # ------------------------------------------------------------------
    # Drawing helpers and theme: graficos, iconos y modo claro/oscuro
    # ------------------------------------------------------------------
    def _draw_figure(self, fig, column=0):
        """Inserta una figura de matplotlib dentro del panel de Tkinter."""

        if self.dark_mode:
            fig.patch.set_facecolor("#2b2b2b")
            for ax in fig.get_axes():
                ax.set_facecolor("#3c3c3c")
                ax.tick_params(colors="white")
                ax.xaxis.label.set_color("white")
                ax.yaxis.label.set_color("white")
                ax.title.set_color("white")
                for spine in ax.spines.values():
                    spine.set_edgecolor("#555555")
                legend = ax.get_legend()
                if legend:
                    legend.get_frame().set_facecolor("#3c3c3c")
                    for text in legend.get_texts():
                        text.set_color("white")
        graph = FigureCanvasTkAgg(fig, master=self.canvas_frame)
        graph.draw()
        pyplot.close(fig)
        widget = graph.get_tk_widget()
        columnspan = 2 if column == 0 else 1
        widget.grid(
            row=0, column=column, columnspan=columnspan,
            padx=5, pady=5, sticky="nsew",
        )

    def _make_dot_icon(self, color, radius=5):
        """Crea un icono circular pequeno para marcadores de mapa."""

        size = radius * 2
        image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        draw.ellipse((0, 0, size - 1, size - 1), fill=color, outline=color)
        return ImageTk.PhotoImage(image)

    def _format_aircraft(self, aircraft):
        """Devuelve una fila uniforme para un movimiento de aeronave."""

        return (
            f"{aircraft.id} {aircraft.airline} "
            f"{aircraft.origin or '-'} {aircraft.landing_time or '-'} "
            f"{aircraft.destination or '-'} {aircraft.departure_time or '-'}"
        )

    def _build_theme_panel(self):
        """Crea el boton inferior que cambia entre modo claro y modo oscuro."""

        frame_buttons = self._button_group("Apariencia", 3)
        self.theme_button = self._add_button(
            frame_buttons, "🌙 Modo oscuro", "#e0e0e0", self.toggle_theme, 0
        )

    def toggle_theme(self):
        """Alterna el tema visual y repinta widgets principales."""

        self.dark_mode = not self.dark_mode
        if self.dark_mode:
            customtkinter.set_appearance_mode("dark")
            self.button_space.configure(fg_color="#2b2b2b")
            self.theme_button.configure(text="☀️ Modo claro")
            self.hour_selector.configure(fg_color="#2b2b2b", button_color="#555555", text_color="white")
        else:
            customtkinter.set_appearance_mode("light")
            self.button_space.configure(fg_color="white")
            self.theme_button.configure(text="🌙 Modo oscuro")
            self.hour_selector.configure(fg_color="white", button_color="#d0d0d0", text_color="black")
        self._apply_theme_recursive(self.root)
        self._apply_textbox_theme()
        self._apply_titlebar_theme()

    def _apply_theme_recursive(self, widget):
        """Recorre todos los widgets y cambia colores segun el tema activo.

        winfo_children() devuelve los widgets hijos. Llamar a esta funcion
        sobre cada hijo permite repintar toda la interfaz sin saber de memoria
        donde esta cada boton, frame o etiqueta.
        """

        dark = self.dark_mode
        frame_bg = "#2b2b2b" if dark else "white"
        root_bg = "#1c1c1c" if dark else "SystemButtonFace"
        fg = "white" if dark else "black"

        wclass = widget.winfo_class()
        try:
            if wclass == "Button":
                orig = self._button_colors.get(str(id(widget)), "#e0e0e0")
                if dark:
                    widget.configure(
                        bg="#3c3c3c", fg="white",
                        activebackground="#505050", activeforeground="white",
                    )
                else:
                    widget.configure(
                        bg=orig, fg="black",
                        activebackground=orig, activeforeground="black",
                    )
            elif wclass == "Labelframe":
                widget.configure(bg=frame_bg, fg=fg)
            elif wclass == "Frame":
                widget.configure(bg=frame_bg)
            elif wclass == "Canvas":
                widget.configure(bg=frame_bg)
            elif wclass == "Label":
                widget.configure(bg=frame_bg, fg=fg)
            elif wclass == "Tk":
                widget.configure(bg=root_bg)
            elif wclass == "Entry":
                if dark:
                    widget.configure(bg="#2b2b2b", fg="white", insertbackground="white")
                else:
                    widget.configure(bg="white", fg="black", insertbackground="black")
        except Exception:
            pass

        for child in widget.winfo_children():
            self._apply_theme_recursive(child)

    def _apply_textbox_theme(self):
        """Aplica colores claro/oscuro a las cajas CTkTextbox registradas."""

        theme = TEXTBOX_DARK if self.dark_mode else TEXTBOX_LIGHT
        for text_box in self._themed_textboxes:
            try:
                text_box.configure(**theme)
            except Exception:
                pass

    def _apply_titlebar_theme(self):
        """Intenta cambiar la barra superior de la ventana en Windows.

        Esta parte usa ctypes porque Tkinter no controla directamente la barra
        del sistema operativo. Si no funciona, se ignora y el programa continua.
        """

        try:
            import ctypes
            DWMWA_USE_IMMERSIVE_DARK_MODE = 20
            value = ctypes.c_int(1 if self.dark_mode else 0)
            hwnd = ctypes.windll.user32.GetParent(self.root.winfo_id())
            ctypes.windll.dwmapi.DwmSetWindowAttribute(
                hwnd,
                DWMWA_USE_IMMERSIVE_DARK_MODE,
                ctypes.byref(value),
                ctypes.sizeof(value),
            )
            # Force a visual refresh of the title bar
            self.root.withdraw()
            self.root.deiconify()
        except Exception:
            pass

def main():
    AirportApp().run()


if __name__ == "__main__":
    main()
