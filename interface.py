#Importamos Tkinter para poder crear la interfaz.

from tkinter import *
#Importamos el canvas que nos permitirá ver gráficos.

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

#Importamos la información del resto del proyecto como funciones y variables.

from aircraft import *
from LEBL import *
#Clase que abre una ventana para poner: código ICAO, latitud y longitud (en formato decimal). El objeto tiene atributos definidos en el __init__, que se modifican una vez el usuario cierra la ventana.

class AirportDataInput:
    def __init__(self):
        self.icao = ""
        self.latitude = 0
        self.longitude = 0

        window = Toplevel()
        window.title("Información del aeropuerto")
        frame_icao_input_box = LabelFrame(window, text="Código ICAO")
        frame_icao_input_box.grid(row=0, column=0, padx=5, pady=5, sticky=N + S + E + W)

        frame_icao_input_box.rowconfigure(0, weight=1)
        frame_icao_input_box.columnconfigure(0, weight=1)

        frame_lat_input_box = tk.LabelFrame(window, text="Latitud")
        frame_lat_input_box.grid(row=1, column=0, padx=5, pady=5, sticky=N + S + E + W)

        frame_lat_input_box.rowconfigure(0, weight=1)
        frame_lat_input_box.columnconfigure(0, weight=1)

        frame_lon_input_box = tk.LabelFrame(window, text="Longitud")
        frame_lon_input_box.grid(row=2, column=0, padx=5, pady=5, sticky=N + S + E + W)

        frame_lon_input_box.rowconfigure(0, weight=1)
        frame_lon_input_box.columnconfigure(0, weight=1)

        #Creamos las cajas de introducción para los datos, que harán referencia a los parámetros de la clase.

        icao_input_box = Entry(frame_icao_input_box)
        icao_input_box.grid(row=0, column=0, padx=5, pady=5, sticky=N + S + E + W)

        lat_input_box = Entry(frame_lat_input_box)
        lat_input_box.grid(row=0, column=0, padx=5, pady=5, sticky=N + S + E + W)

        lon_input_box = Entry(frame_lon_input_box)
        lon_input_box.grid(row=0, column=0, padx=5, pady=5, sticky=N + S + E + W)

        #Creamos un botón para la confirmación de los datos. Este botón llamará a una función que asignarà los valores de las cajas de texto a los parámetros de la clase.

        close_popup_Button = Button(window, text="Añadir aeropuerto", bg='white', fg="black", command=lambda: self.CloseAirportInput(window, icao_input_box, lat_input_box, lon_input_box))
        close_popup_Button.grid(row=3, column=0, padx=5, pady=5, sticky=N + S + E + W)
        window.wait_window()

    #Función que guarda los datos de las cajas de introducción y cierra la ventana.

    def CloseAirportInput(self, window, icao_box, lat_box, lon_box):
        self.icao = icao_box.get()
        self.latitude = float(lat_box.get())
        self.longitude = float(lon_box.get())
        window.destroy()

#Clase que abre una ventana para poner el código ICAO.
class AirportIcaoInput:
    def __init__(self):
        self.icao = ""

        window = Toplevel()
        window.title("Información del aeropuerto")
        frame_icao_input_box = LabelFrame(window, text="Código ICAO")
        frame_icao_input_box.grid(row=0, column=0, padx=5, pady=5, sticky=N + S + E + W)

        frame_icao_input_box.rowconfigure(0, weight=1)
        frame_icao_input_box.columnconfigure(0, weight=1)

        #Creamos las cajas de introducción para los datos, que harán referencia a los parámetros de la clase.

        icao_input_box = Entry(frame_icao_input_box)
        icao_input_box.grid(row=0, column=0, padx=5, pady=5, sticky=N + S + E + W)

        #Creamos un botón para la confirmación de los datos. Este botón llamará a una función que asignarà los valores de las cajas de texto a los parámetros de la clase.

        close_popup_Button = Button(window, text="Introducir", bg='white', fg="black", command=lambda: self.CloseAirportInput(window, icao_input_box))
        close_popup_Button.grid(row=3, column=0, padx=5, pady=5, sticky=N + S + E + W)
        window.wait_window()

    #Función que guarda el código ICAO y cierra la ventana.

    def CloseAirportInput(self, window, icao_box):
        self.icao = icao_box.get()
        window.destroy()

#Esta función actualizará la caja de texto para que enseñe todos los aeropuertos de la lista actualizados.

def RefreshAirports():
    global airports
    airports_text_box.delete("1.0", "end")
    for i in range(len(airports)):
        lat, lon = FormatDecimals(airports[i].latitude, airports[i].longitude)
        formated_text = airports[i].icao + " " + lat + " " + lon + "\n"
        airports_text_box.insert(tk.END, formated_text)

#Función de cargar aeropuertos nuevos desde un archivo.

def LoadAirportsButton():
    global airports
    file = filedialog.askopenfilename(title="Selecciona un archivo")
    if file:
        airports = LoadAirports(file)
    #Una vez cargados los aeropuertos y almacenados en la lista 'airports', hacemos que en la caja de aeropuertos salgan los aeropuertos del fichero.
    RefreshAirports()

#Función para que el usuario pueda añadir un aeropuerto nuevo mediante la introducción de datos.

def AddAirportButton():
    global airports
    airport_data = AirportDataInput()
    icao = airport_data.icao
    lat = airport_data.latitude
    lon = airport_data.longitude
    if icao != "":
        airport = Airport(icao, lat, lon)
        AddAirport(airports, airport)
        RefreshAirports()

#Función para borrar un aeropuerto de la lista.

def DeleteAirportButton():
    global airports
    airport_data = AirportIcaoInput()
    icao = airport_data.icao
    if icao != "":
        RemoveAirport(airports, icao)
        RefreshAirports()

#Función que asigna el atributo Schengen a un cierto aeropuerto.

def SetSchengenButton():
    global airports
    for airport in airports:
        SetSchengen(airport)
    messagebox.showinfo("Información", "Atributo Schengen actualizado para todos los aeropuertos.")

#Función que crea un fichero con únicamente los aeropuertos Schengen y enseña un mensaje cuando acaba.

def SaveSchengenAirportsButton(airports, filename):
    SaveSchengenAirports(airports, filename)
    messagebox.showinfo("Información", "Los aeropuertos Schengen se han guardado en un fichero correctamente.")

#Función que usamos para enseñar el gráfico en la interfaz.

def PlotAirportsInCanvas(airports):
   #Creamos el gráfico que usaremos, donde fig es la imagen y x son los datos.
   fig, x = pyplot.subplots()


   #Cogemos los datos que usaremos.
   x1, x2 = PlotAirports(airports)


   #Introducimos los datos en el gráfico.
   x.bar("Aeropuertos", x1, color="#037ef3")
   x.bar("Aeropuertos", x2, color="#f85a40")


   #Acabamos de editar el gráfico.
   pyplot.title("Aeropuertos Schengen")
   pyplot.legend(["Schengen", "No Schengen"])


   #Dibujamos el gráfico en la interfaz.
   graph = FigureCanvasTkAgg(fig, master=canvas_frame)
   graph.draw()
   canvas_content = graph.get_tk_widget()
   canvas_content.grid(row=0, column=0, padx=5, pady=5, sticky=N + S + E + W)

#Funciones para versión 2.

#Función para actualizar el cuadro de texto de las llegadas.

def RefreshArrivals():
    global arrivals
    arrivals_text_box.delete("1.0", "end")
    for i in range(len(arrivals)):
        formated_text = arrivals[i].id + " " + arrivals[i].airline + " " + arrivals[i].origin + " " + arrivals[i].landing_time + "\n"
        arrivals_text_box.insert(tk.END, formated_text)

#Función para cargar un fichero con la lista de llegadas.

def LoadArrivalsButton():
    global arrivals
    file = filedialog.askopenfilename(title="Selecciona un archivo")
    if file:
        arrivals = LoadArrivals(file)
    # Una vez cargadas las llegadas y almacenados en la lista 'arrivals', hacemos que en la caja de legadas salgan las llegadas del fichero.
    RefreshArrivals()

#Función para guardar las llegadas en un fichero.

def SaveArrivalsButton():
    global arrivals
    SaveFlights(arrivals, "llegadas.txt")
    messagebox.showinfo("Información", "Las llegadas se han guardado en el fichero 'llegadas.txt'.")

#Función para enseñar el gráfico de llegadas en la interfaz a partir de la lista 'arrivals'.

def PlotArrivalsInCanvas(arrivals):
   # Creamos el gráfico que usaremos, donde fig es la imagen y x son los datos.
   fig, x = pyplot.subplots()


   # Cogemos los datos que usaremos.
   x1, y1 = PlotArrivals(arrivals)


   # Introducimos los datos en el gráfico.
   x.bar(x1, y1, color="#037ef3")


   # Acabamos de editar el gráfico.
   pyplot.title("Llegadas por horas")
   pyplot.xlabel = ("Franjas horarias")
   pyplot.ylabel = ("Llegadas")
   pyplot.xticks(range(len(x1)), fontsize=5)
   pyplot.grid(linewidth=0.25)


   # Dibujamos el gráfico en la interfaz.
   graph = FigureCanvasTkAgg(fig, master=canvas_frame)
   graph.draw()
   canvas_content = graph.get_tk_widget()
   canvas_content.grid(row=0, column=0, padx=5, pady=5, sticky=N + S + E + W)

#Función para enseñar el gráfico de aerolíneas en la interfaz a partir de la lista 'arrivals'.

def PlotAirlinesInCanvas(arrivals):
   # Creamos el gráfico que usaremos, donde fig es la imagen y x son los datos.
   fig, x = pyplot.subplots()


   # Cogemos los datos que usaremos.
   x1, y1 = PlotAirlines(arrivals)


   # Introducimos los datos en el gráfico.
   x.bar(x1, y1, color="#037ef3")


   # Acabamos de editar el gráfico.
   pyplot.grid(linewidth=0.25)
   pyplot.title("Vuelos por aerolínea")


   # Dibujamos el gráfico en la interfaz.
   graph = FigureCanvasTkAgg(fig, master=canvas_frame)
   graph.draw()
   canvas_content = graph.get_tk_widget()
   canvas_content.grid(row=0, column=0, padx=5, pady=5, sticky=N + S + E + W)

#Función para enseñar el gráfico de vuelos Schengen y no Schengen en la interfaz a partir de la lista 'arrivals'.

def PlotFlightsTypeInCanvas(arrivals):
   # Creamos el gráfico que usaremos, donde fig es la imagen y x son los datos.
   fig, x = pyplot.subplots()


   # Cogemos los datos que usaremos.
   x1, x2 = PlotFlightsType(arrivals)


   # Introducimos los datos en el gráfico.
   x.bar("Aeropuertos", x1, color="#037ef3")
   x.bar("Aeropuertos", x2, color="#f85a40")


   # Acabamos de editar el gráfico.
   pyplot.title("Procedencia de los vuelos")
   pyplot.legend(["Schengen", "No Schengen"])


   # Dibujamos el gráfico en la interfaz.
   graph = FigureCanvasTkAgg(fig, master=canvas_frame)
   graph.draw()
   canvas_content = graph.get_tk_widget()
   canvas_content.grid(row=0, column=0, padx=5, pady=5, sticky=N + S + E + W)

#Función que solo enseña las trayectorias de los vuelos de larga distáncia.

def MapLongDistanceFlights():
    global arrivals
    global airports
    long_distance_flights = LongDistanceArrivals(arrivals, airports)
    MapFlights(long_distance_flights, airports)

#Funciones para la versión 3.

#Función LoadBarcelonaButton que crea un popup donde el usuario puede escoger el fichero con los datos del aeropuerto de Barcelona.

def LoadBarcelonaButton():
    global bcn
    file = filedialog.askopenfilename(title="Selecciona un archivo")
    if file:
        bcn = LoadAirportStructure(file)
    RefreshGates()

# Hace un bucle para asignar los vuelos a las gates libres, habrá un momento

def AssignGatesButton():
    global bcn
    global arrivals
    global airports
    for flight in arrivals:
        AssignGate(bcn, flight)
    RefreshGates()



#Función RefreshGates que actualiza el cuadro de texto de Ocupación de Puertas para que enseñe todas las puertas de las terminales y su estado.
def RefreshGates():
    global bcn
    flights_without_assignment = arrivals
    gate_occupancy_text_box.delete("1.0", "end")
    texto = "GATES OCUPACIÓN VUELO\n"
    for gate in GateOccupancy(bcn):
        texto = texto + str(gate[0]) + " " + str(gate[1]) + " " + str(gate[2]) + "\n"
        i = 0
        encontrado = False
        while i < len(flights_without_assignment) and not encontrado:
            if flights_without_assignment[i].id == str(gate[2]):
                flights_without_assignment.pop(i)
            else:
                i = i + 1
    texto = texto + "VUELOS SIN ASIGNAR\n"
    for flight in flights_without_assignment:
        texto = texto + str(flight.id) + "\n"
    
    gate_occupancy_text_box.insert(tk.END, texto)

#Creamos la lista que guardarà los aeropuertos.

airports = []

#Creamos la lista que guardarà las llegadas.

arrivals = []

#Creamos la variable que guardará la información del aeropuerto.

bcn = None

#Creamos la ventana con su título, tamaño y filas y columnas.

main_interface = Tk()
main_interface.title("Administrador de aeropuertos")
main_interface.geometry("1200x800")
main_interface.rowconfigure(0, weight=1)
main_interface.rowconfigure(1, weight=1)
main_interface.columnconfigure(0, weight=1)
main_interface.columnconfigure(1, weight=1)
main_interface.columnconfigure(2, weight=75)
main_interface.columnconfigure(3, weight=75)
main_interface.columnconfigure(4, weight=50)

#Creamos el espacio etiquetado para los botones relacionados con los aeropuertos.

frame_airports_buttons = tk.LabelFrame(main_interface, text ="Aeropuertos")
frame_airports_buttons.grid(row=0, column=0, padx=5, pady=5, sticky=N + S + E + W)

#Configuramos este espacio etiquetado para que pueda contener los botones añadiendo filas y columnas.

frame_airports_buttons.rowconfigure(0, weight=1)
frame_airports_buttons.rowconfigure(1, weight=1)
frame_airports_buttons.rowconfigure(2, weight=1)
frame_airports_buttons.rowconfigure(3, weight=1)
frame_airports_buttons.rowconfigure(4, weight=1)
frame_airports_buttons.rowconfigure(5, weight=1)
frame_airports_buttons.rowconfigure(6, weight=1)
frame_airports_buttons.columnconfigure(0, weight=1)

#Creamos el espacio etiquetado para el cuadro de texto relacionado con los aeropuertos.

frame_airports_text_box = tk.LabelFrame(main_interface, text ="Aeropuertos")
frame_airports_text_box.grid(row=0, column=2, padx=5, pady=5, sticky=N + S + E + W)

#Configuramos este espacio etiquetado para que los objetos en su interior ocupen su espacio asignado.

frame_airports_text_box.rowconfigure(0, weight=1)
frame_airports_text_box.columnconfigure(0, weight=1)

#Creamos cada uno de los botones con uso en el espacio correspondiente y con sus nombres. También les asignamos las funciones de las acciones que deben hacer.

load_airports_Button = Button(frame_airports_buttons, text="Cargar aeropuertos", bg='pink', fg="black", command=LoadAirportsButton)
load_airports_Button.grid(row=0, column=0, padx=5, pady=5, sticky = N + S + E + W)

add_airport_Button = Button(frame_airports_buttons, text="Añadir aeropuerto", bg='pink', fg="black", command=AddAirportButton)
add_airport_Button.grid(row=1, column=0, padx=5, pady=5, sticky = N + S + E + W)

delete_airport_Button = Button(frame_airports_buttons, text="Eliminar aeropuerto", bg='pink', fg="black", command=DeleteAirportButton)
delete_airport_Button.grid(row=2, column=0, padx=5, pady=5, sticky = N + S + E + W)

change_schengen_airport_Button = Button(frame_airports_buttons, text="Assignar aeropuertos Schengen", bg='pink', fg="black", command=SetSchengenButton)
change_schengen_airport_Button.grid(row=3, column=0, padx=5, pady=5, sticky = N + S + E + W)

save_schengen_airports_Button = Button(frame_airports_buttons, text="Guardar aeropuertos Schengen", bg='pink', fg="black", command=lambda:SaveSchengenAirportsButton(airports, "schengen.txt"))
save_schengen_airports_Button.grid(row=4, column=0, padx=5, pady=5, sticky = N + S + E + W)

graph_airports_Button = Button(frame_airports_buttons, text="Gráfico aeropuertos Schengen", bg='light yellow', fg="black", command=lambda:PlotAirportsInCanvas(airports))
graph_airports_Button.grid(row=5, column=0, padx=5, pady=5, sticky = N + S + E + W)

map_airports_Button = Button(frame_airports_buttons, text="Mapa de aeropuertos", bg='light blue', fg="black", command=lambda:MapAirports(airports))
map_airports_Button.grid(row=6, column=0, padx=5, pady=5, sticky = N + S + E + W)

#Creamos el quadro de texto para la introducción y visualización de datos sobre aeropuertos.

airports_text_box = Text(frame_airports_text_box)
airports_text_box.grid(row=0, column=0, padx=5, pady=5, sticky = N + S + E + W)

#Botones de la versión 2.

#Creamos el espacio etiquetado para los botones relacionados con las llegadas.

frame_arrivals_buttons = tk.LabelFrame(main_interface, text ="Vuelos")
frame_arrivals_buttons.grid(row=0, column=1, padx=5, pady=5, sticky=N + S + E + W)

#Configuramos este espacio etiquetado para que pueda contener los botones añadiendo filas y columnas.

frame_arrivals_buttons.rowconfigure(0, weight=1)
frame_arrivals_buttons.rowconfigure(1, weight=1)
frame_arrivals_buttons.rowconfigure(2, weight=1)
frame_arrivals_buttons.rowconfigure(3, weight=1)
frame_arrivals_buttons.rowconfigure(4, weight=1)
frame_arrivals_buttons.rowconfigure(5, weight=1)
frame_arrivals_buttons.rowconfigure(6, weight=1)
frame_arrivals_buttons.columnconfigure(0, weight=1)

#Creamos el espacio etiquetado para el cuadro de texto relacionado con las llegadas.

frame_arrivals_text_box = tk.LabelFrame(main_interface, text ="Vuelos")
frame_arrivals_text_box.grid(row=0, column=3, padx=5, pady=5, sticky=N + S + E + W)

#Configuramos este espacio etiquetado para que los objetos en su interior ocupen su espacio asignado.

frame_arrivals_text_box.rowconfigure(0, weight=1)
frame_arrivals_text_box.columnconfigure(0, weight=1)

#Creamos cada uno de los botones con uso en el espacio correspondiente y con sus nombres. También les asignamos las funciones de las acciones que deben hacer.

load_arrivals_Button = Button(frame_arrivals_buttons, text="Cargar llegadas", bg='pink', fg="black", command=LoadArrivalsButton)
load_arrivals_Button.grid(row=0, column=0, padx=5, pady=5, sticky = N + S + E + W)

save_arrivals_Button = Button(frame_arrivals_buttons, text="Guardar llegadas", bg='pink', fg="black", command=SaveArrivalsButton)
save_arrivals_Button.grid(row=1, column=0, padx=5, pady=5, sticky = N + S + E + W)

plot_arrivals_Button = Button(frame_arrivals_buttons, text="Gráfico llegadas por hora", bg='light yellow', fg="black", command=lambda:PlotArrivalsInCanvas(arrivals))
plot_arrivals_Button.grid(row=2, column=0, padx=5, pady=5, sticky = N + S + E + W)

plot_airlines_Button = Button(frame_arrivals_buttons, text="Gráfico llegadas por aerolínea", bg='light yellow', fg="black", command=lambda:PlotAirlinesInCanvas(arrivals))
plot_airlines_Button.grid(row=3, column=0, padx=5, pady=5, sticky = N + S + E + W)

plot_schengen_arrivals_Button = Button(frame_arrivals_buttons, text="Gráfico llegadas Schengen", bg='light yellow', fg="black", command=lambda:PlotFlightsTypeInCanvas(arrivals))
plot_schengen_arrivals_Button.grid(row=4, column=0, padx=5, pady=5, sticky = N + S + E + W)

map_arrivals_Button = Button(frame_arrivals_buttons, text="Mapa trayectorias", bg='light blue', fg="black", command=lambda:MapFlights(arrivals, airports))
map_arrivals_Button.grid(row=5, column=0, padx=5, pady=5, sticky = N + S + E + W)

map_long_arrivals_Button = Button(frame_arrivals_buttons, text="Mapa trayectorias (>2000km)", bg='light blue', fg="black", command=MapLongDistanceFlights)
map_long_arrivals_Button.grid(row=6, column=0, padx=5, pady=5, sticky = N + S + E + W)

#Creamos el quadro de texto para la introducción y visualización de datos sobre llegadas.

arrivals_text_box = Text(frame_arrivals_text_box)
arrivals_text_box.grid(row=0, column=0, padx=5, pady=5, sticky = N + S + E + W)

#Creamos el espacio para el canvas que enseñará gráficos y el mapa de Google Earth.

canvas_frame = tk.LabelFrame(main_interface, text="Gráficos y mapas")
canvas_frame.grid(row=0, column=4, padx=5, pady=5, sticky=N + S + E + W)


canvas_frame.rowconfigure(0, weight=25)
canvas_frame.columnconfigure(0, weight=25)


#Creamos el canvas donde enseñaremos los gráficos y mapas.


canvas_content = Canvas(canvas_frame, bg="White", width=650, height=500)


canvas_content.grid(row=0, column=0, padx=5, pady=5, sticky = N + S + E + W)

#Interfaz de la versión 3.

#Caja para los botones de la versión 3.

frame_barcelona_buttons = tk.LabelFrame(main_interface, text ="Barcelona")
frame_barcelona_buttons.grid(row=1, column=0, padx=5, pady=5, sticky=N + S + E + W)

#Configuramos este espacio etiquetado para que pueda contener los botones añadiendo filas y columnas.

frame_barcelona_buttons.rowconfigure(0, weight=1)
frame_barcelona_buttons.rowconfigure(1, weight=1)
frame_barcelona_buttons.columnconfigure(0, weight=1)

#Creamos cada uno de los botones con uso en el espacio correspondiente y con sus nombres. También les asignamos las funciones de las acciones que deben hacer.

load_barcelona_Button = Button(frame_barcelona_buttons, text="Cargar Barcelona", bg='pink', fg="black", command=LoadBarcelonaButton)
load_barcelona_Button.grid(row=0, column=0, padx=5, pady=5, sticky = N + S + E + W)

assign_gate_Button = Button(frame_barcelona_buttons, text="Assignar puerta a llegada", bg='pink', fg="black", command=AssignGatesButton)
assign_gate_Button.grid(row=1, column=0, padx=5, pady=5, sticky = N + S + E + W)

#Creamos la caja para la información de la ocupación de puertas.

frame_gate_occupancy = tk.LabelFrame(main_interface, text ="Ocupación de puertas")
frame_gate_occupancy.grid(row=1, column=2, columnspan=3, padx=5, pady=5, sticky=N + S + E + W)

#Configuramos este espacio etiquetado para que pueda contener el cuadro de texto.

frame_gate_occupancy.rowconfigure(0, weight=1)
frame_gate_occupancy.columnconfigure(0, weight=1)

#Creamos el quadro de texto para la introducción y visualización de datos sobre la ocupación de puertas.

gate_occupancy_text_box = Text(frame_gate_occupancy)
gate_occupancy_text_box.grid(row=0, column=0, padx=5, pady=5, sticky = N + S + E + W)

#Llamamos .mainloop(), que permite el uso de la interfaz.

main_interface.mainloop()