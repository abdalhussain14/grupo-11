#Importamos matplotlib para poder hacer el gráfico de los aeropuertos Schengen.

import math
from airport import *

#Para poder enseñar mensajes de error o de información, usamos la función messagebox de tkinter.

from tkinter import messagebox

#Creamos la clase que usaremos para describir a los vuelos con todos sus datos.

class Aircraft:
    def __init__(self, aircraft_id, airline, origin="", landing_time="", destination="", departure_time=""):
        self.id = aircraft_id
        self.airline = airline
        self.origin = origin
        self.landing_time = landing_time
        self.destination = destination
        self.departure_time = departure_time

#Esta función nos permitirá cargar los datos de un fichero con la información de las llegadas.

def LoadArrivals(filename):
    file = open(filename, 'r')
    lines = file.readlines()
    file.close()
    arrivals = []
    wrong_lines = 0

    #Leemos las líneas guardadas en la lista 'lines'.

    if len(lines) == 0:
        messagebox.showinfo("Error", "Fichero vacío, no se ha podido cargar.")
    else:
        for i in range(1, len(lines)):
            line = lines[i]
            aircraft_id = line.split()[0]
            origin = line.split()[1]
            arrival_time = line.split()[2]

            #We simplify the arrival_time if possible.

            if arrival_time[0] == "0":
                arrival_time = arrival_time[1:]

            airline = line.split()[3]

            #Sólo añadiremos las líneas con formato correcto.

            if len(origin) == 4  and len(airline) == 3 and (len(arrival_time) == 4 or len(arrival_time) == 5):
                arrival_data = Aircraft(aircraft_id, airline, origin, arrival_time)
                arrivals.append(arrival_data)
            else:
                wrong_lines = wrong_lines + 1

    #Si hemos tenido que eliminar líneas, enseñamos un mensaje.

    if wrong_lines == 1:
        messagebox.showinfo("Líneas erróneas", "Se ha eliminado una línea por contener información no válida.")
    elif wrong_lines > 0:
        message = "Se han eliminado " + str(wrong_lines) + " líneas por contener información no válida."
        messagebox.showinfo("Líneas erróneas", message)

    return arrivals

#Esta función genera un gráfico con el número de llegadas cada hora.

def PlotArrivals(arrivals):
    hours = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23]
    frequencies = [0] * 24

    #Por cada llegada, usamos la hora como índice para las horas, y contamos las llegadas en el mismo índice en frecuencias.

    if len(arrivals) > 0:
        for aircraft in arrivals:
            hour = int(aircraft.landing_time.split(":")[0])
            if hours[hour] == hour:
                frequencies[hour] = frequencies[hour] + 1

        return hours, frequencies

    else:
        messagebox.showinfo("Error", "No hay información sobre llegadas. Para importar información sobre llegadas, pulse el botón 'Cargar llegadas' y seleccione el fichero 'Arrivals.txt'.")

#Esta función guarda las llegadas en un fichero.

def SaveFlights(arrivals, filename):
    if len(arrivals) > 0:
        file = open(filename, 'w')
        file.write("AIRCRAFT ORIGIN ARRIVAL AIRLINE\n")
        for aircraft in arrivals:
            if aircraft.id == " ":
                aircraft.id = "-"
            if aircraft.origin == " ":
                aircraft.origin = "-"
            if aircraft.landing_time == " ":
                aircraft.id = "-"
            if aircraft.airline == " ":
                aircraft.airline = "-"
            file.write(f"{aircraft.id} {aircraft.origin} {aircraft.landing_time} {aircraft.airline}\n")
        file.close()
    else:
        messagebox.showinfo("Error", "No hay información sobre llegadas. Para importar información sobre llegadas, pulse el botón 'Cargar llegadas' y seleccione el fichero 'Arrivals.txt'.")

#Esta función genera un gráfico con el número de llegadas de cada aerolínea.

def PlotAirlines(arrivals):
    if len(arrivals) > 0:
        airlines = []
        for aircraft in arrivals:
            if aircraft.airline not in airlines:
                airlines.append(aircraft.airline)
        flights_per_airline = [0] * len(airlines)
        for aircraft in arrivals:
            i = airlines.index(aircraft.airline)
            flights_per_airline[i] = flights_per_airline[i] + 1
        return airlines, flights_per_airline
    else:
        messagebox.showinfo("Error", "La lista de vuelos està vacía.")

#Esta nos dice cuantas llegadas provienen de aeropuertos de la zona Schengen y fuera de esta.

def PlotFlightsType(arrivals):
    if len(arrivals) > 0:
        schengen_airports = 0
        not_schengen_airports = 0
        for aircraft in arrivals:
            if IsSchengenAirport(aircraft.origin):
                schengen_airports = schengen_airports + 1
            else:
                not_schengen_airports = not_schengen_airports + 1

        return schengen_airports, not_schengen_airports
    else:
        messagebox.showinfo("Error", "La lista de vuelos està vacía.")

# Función que calcula la distancia en línea recta entre el aeropuerto de El Prat (LEBL) y otro aeropuerto.

def HarvesineDistance(airport):
    R = 6371
    # LEBL DATA
    lat1 = math.radians(41.1749)
    lon1 = math.radians(2.0442)
    # ANOTHER AIRPORT DATA
    lat2 = math.radians(airport.latitude)
    lon2 = math.radians(airport.longitude)

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    distance = R * c
    return distance

# Devuelve una lista con los vuelos que llegan de aeropuertos que están a más de 2000km de distancia

def LongDistanceArrivals(arrivals, airports):
    long_distance_arrivals = []
    for aircraft in arrivals:
        origin_airport = GetAirport(airports, aircraft.origin)
        if origin_airport is not None and HarvesineDistance(origin_airport) > 2000:
            long_distance_arrivals.append(aircraft)
    return long_distance_arrivals

#Función que nos da el mapa de las trayectorias de las llegadas a Barcelona.

def MapFlights(arrivals, airports):
    kml_file = open("flights_map.kml", "w")
    kml_file.write('<kml xmlns="http://www.opengis.net/kml/2.2">\n<Document>')
    # amarillo f142FDff
    # rojo fDC143Cf
    kml_file.write(
        '\n"<Style id="lineaRoja"><LineStyle><color>fDC143Cf</color><width>2</width></LineStyle></Style>"')
    kml_file.write(
        '\n"<Style id="lineaAmarilla"><LineStyle><color>f142FDff</color><width>2</width></LineStyle></Style>"\n')
    for aircraft in arrivals:
        origin_airport = GetAirport(airports, aircraft.origin)
        if IsSchengenAirport(aircraft.origin):
            kml_file.write(
                "<Placemark>\n<name>Ruta " + aircraft.origin + "- LEBL</name>\n<styleUrl>#lineaAmarilla</styleUrl>\n<LineString>\n<altitudeMode>clampToGround</altitudeMode>\n<extrude>1</extrude>\n<tessellate>1</tessellate>\n<coordinates>\n" + str(origin_airport.longitude) + "," + str(origin_airport.latitude) + "\n2.0442,41.1749" "\n</coordinates>\n</LineString>\n</Placemark>\n")
        else:
            kml_file.write(
                "<Placemark>\n<name>Ruta " + aircraft.origin + "- LEBL</name>\n<styleUrl>#lineaRoja</styleUrl>\n<LineString>\n<altitudeMode>clampToGround</altitudeMode>\n<extrude>1</extrude>\n<tessellate>1</tessellate>\n<coordinates>\n" + str(origin_airport.longitude) + "," + str(origin_airport.latitude) + "\n2.0442,41.1749" "\n</coordinates>\n</LineString>\n</Placemark>\n")
    kml_file.write('</Document>\n</kml>')
    kml_file.close()
    os.startfile("flights_map.kml")

"""
Función que abre un archivo indicado en el input, que contiene la información sobre las salidas. A partir de este crea una lista de vuelos que salen.
CONSIDERACIONES:
- Como el archivo sólo contiene datos relativos a la salida, habrá variables del objeto Aircraft que estarán vacías.
- Si el archivo no existe, la función devuelve un error y una lista vacía.
- Se omite cualquier línea que no contenga al menos 4 datos para evitar errores de ejecución.
"""
def LoadDepartures(filename):
    try:
        file = open(filename, "r")
        salidas = []
        categorias = file.readline()
        linea = file.readline().strip()
        while linea != "":
            contenido = linea.split()
            # Condicional de seguridad: comprobamos que haya al menos 4 elementos
            if len(contenido) >= 4:
                aircraft_id = contenido[0]
                destination = contenido[1]
                departure_time = contenido[2]
                airline = contenido[3]
                salidas.append(Aircraft(aircraft_id, airline, destination=destination, departure_time=departure_time))
            else:
                # Imprimir en consola si encuentra una línea defectuosa
                print(f"ADVERTENCIA aircraft.py: Línea ignorada por formato incorrecto.")
            linea = file.readline().strip()
    except FileNotFoundError:
        print("ERROR: El archivo de salidas no ha sido encontrado.")
        salidas = []
    return salidas

# Función necesaria para la función MergeMovements que viene a continuación. Básicamente transforma tiempo de formato hh:mm a minutos para en la función MergeMovements asegurarnos que la salida se produce después de la llegada.
def TimeToMinutes(time_str):
    if not time_str:
        return -1
    parts = time_str.split(':')
    return int(parts[0]) * 60 + int(parts[1])

"""
Función que recibe dos listas: arrivals y departures. Devuelve una nueva lista con la información completa de los vuelos.
En caso de que el avión tenga llegada y salida, se fusionarán los datos en un solo objeto, si la hora de llegada es antes de la hora de salida. En caso de que el avión sólo tenga entrada o sólo tenga salida se incluirá en la lista sin cambios.
En el caso concreto en el que el avión tenga llegada y salida, pero que la salida sea antes que la llegada, se incluirán por separado. Siendo el de salida un NightAircraft.
"""
def MergeMovements(arrivals, departures):
    aircrafts = []
    remaining_arrivals = arrivals.copy()  # copia para poder modificar
    remaining_departures = departures.copy()

    for arrival in arrivals:
        for departure in departures:
            if departure.id == arrival.id and arrival in remaining_arrivals and departure in remaining_departures and TimeToMinutes(arrival.landing_time) < TimeToMinutes(departure.departure_time):
                aircrafts.append(Aircraft(arrival.id, arrival.airline, arrival.origin, arrival.landing_time, departure.destination, departure.departure_time))
                remaining_arrivals.remove(arrival)
                remaining_departures.remove(departure)

    for arrival in remaining_arrivals:
        aircrafts.append(arrival)
    for departure in remaining_departures:
        aircrafts.append(departure)

    return aircrafts

"""
Función que, a partir de una lista de aircrafts (cómo la que devuelve MergeMovements), devuelve otra con los aviones que solo tengan salida.
Si la lista de entrada está vacía, sale un error en consola.
"""
def NightAircraft(aircrafts):
    if aircrafts == []:
        night_aircrafts = None
        print("ERROR aircraft.py: NightAircraft. La lista de aviones está vacía.")
    else:
        night_aircrafts = []
        for aircraft in aircrafts:
            if aircraft.landing_time == "" and aircraft.departure_time != "":
                night_aircrafts.append(aircraft)
    return night_aircrafts
