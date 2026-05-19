#Importamos matplotlib para poder hacer el gráfico de los aeropuertos Schengen, además de 'os' para abrir Google Earth y tkinter para enseñar mensajes de error.

import matplotlib.pyplot as pyplot
import os
import tkinter as tk
from tkinter import filedialog, messagebox

#Creamos una clase que usaremos para definir los datos de cada aeropuerto.

class Airport:
    #Definimos los parámetros iniciales del aeropuerto.
    def __init__(self, icao_code, latitude, longitude):
        self.icao = icao_code
        self.latitude = latitude
        self.longitude = longitude
        self.schengen = False

#Definimos una función que tome datos de latitud y longitud en el formato del archivo y los transforme a decimales.

def ToDecimalConverter(lat, lon):
    lat_point = lat[1:]
    i = len(lat_point) - 4
    new_lat = lat_point[:i] + "." + lat_point[i:]
    new_lat = float(new_lat)

    if lat[0] == "S":
        new_lat = new_lat * -1

    lon_point = lon[1:]
    i = len(lon_point) - 4
    new_lon = lon_point[:i] + "." + lon_point[i:]
    new_lon = float(new_lon)

    if lon[0] == "W":
        new_lon = new_lon * -1
    return new_lat, new_lon

#Con esta función hacemos el proceso contrario, de pasar de decimal a con letra.

def FormatDecimals(lat, lon):
    south = False
    west = False
    lat = list(str(round(lat, 4)))
    lon = list(str(round(lon, 4)))
    if lat[0] == "-":
        south = True
        lat = lat[1:]
    if lon[0] == "-":
        west = True
        lon = lon[1:]

    #Para encontrar número de latitud.

    i = 0
    encontrado = False
    while i < len(lat) and not encontrado:
        if lat[i] == ".":
            encontrado = True
        else:
            i = i + 1
    if encontrado:
        while len(lat[i +1:]) < 4:
            lat.append("0")
        while len(lat[:i]) < 2:
            lat.append("0")
            n = 0
            j = len(lat) - 1
            while j > n:
                lat[j] = lat[j - 1]
                j = j - 1
            lat[n] = "0"
            i = i + 1
        lat = "".join(lat[:i] + lat[i + 1:])

    #Para encontrar el número de longitud.

    i = 0
    encontrado = False
    while i < len(lon) and not encontrado:
        if lon[i] == ".":
            encontrado = True
        else:
            i = i + 1
    if encontrado:
        while len(lon[i +1:]) < 4:
            lon.append("0")
        while len(lon[:i]) < 3:
            lon.append("0")
            n = 0
            j = len(lon) - 1
            while j > n:
                lon[j] = lon[j - 1]
                j = j - 1
            lon[n] = "0"
            i = i + 1
        lon = "".join(lon[:i] + lon[i + 1:])

    if south:
        lat = "S" + lat
    else:
        lat = "N" + lat

    if west:
        lon = "W" + lon
    else:
        lon = "E" + lon

    return lat, lon

#Función que devuelve verdadero en caso de que el código ICAO pertenezca a la zona Schengen y falso en caso contrario.

def IsSchengenAirport(icao_code):
    country_codes = ['LO', 'EB', 'LK', 'LC', 'EK', 'EE', 'EF', 'LF', 'ED', 'LG', 'EH', 'LH',
                     'BI', 'LI', 'EV', 'EY', 'EL', 'LM', 'EN', 'EP', 'LP', 'LZ', 'LJ', 'LE', 'ES',
                     'LS']
    country_code = icao_code[0:2]
    if country_code in country_codes:
        return True
    else:
        return False

#Función que coge un aeropuerto y lo asigna como aeropuerto Schengen si pertenece a la zona Schengen.

def SetSchengen(airport):
    if IsSchengenAirport(airport.icao):
        airport.schengen = True
    else:
        airport.schengen = False

#Función que devuelve los datos principales del aeropuerto en la consola.

def PrintAirport(airport):
    print('ICAO Code:', airport.icao)
    print('Latitude:', airport.latitude)
    print('Longitude:', airport.longitude)
    print('Schengen:', airport.schengen)

#Creamos una lista con los aeropuertos y los datos de este a partir del archivo que se aporta como argumento.

def LoadAirports(filename):
    #Abrimos el archivo en 'read' y creamos una lista con todas las líneas, que son cada aeropuerto con sus datos de latitud y longitud. Formato: BIKF N635906 W0223620
    file = open(filename, 'r')
    lines = file.readlines()
    airports = []
    #Cada aeropuerto en la lista 'lines' lo añadimos a una lista 'airports' como lista, con las componentes del código ICAO del aeropuerto y las coordenadas en grados decimales.
    for i in range(1, len(lines)):
        line = lines[i]
        airport = line.split()[0]
        lat = line.split()[1]
        lon = line.split()[2]

        new_lat, new_lon = ToDecimalConverter(lat, lon)

        data_airport = Airport(airport, new_lat, new_lon)
        airports.append(data_airport)

    return airports

#Función que guarda todos los aeropuertos que sean Schengen en un archivo 'filename'.

def SaveSchengenAirports(airports, filename):
    try:
        schengen_airports = []
        for airport in airports:
            icao_code = airport.icao
            if IsSchengenAirport(icao_code):
                schengen_airports.append(airport)

        file = open(filename, 'w')
        file.write('CODE LAT LON')

        for airport in schengen_airports:
            lat, lon = FormatDecimals(airport.latitude, airport.longitude)
            file.write("\n" + airport.icao + " " + lat + " " + lon)

    except IndexError:
        messagebox.showinfo("Información", "Error en la lista de introducción 'airports' en 'SaveSchengenAirports'.")

#Función que añade un aeropuerto a la lista de aeropuertos.

def AddAirport (airports, airport):
    icao_code = airport.icao
    encontrado = False
    i = 0
    while not encontrado and i < len(airports):
        if airports[i].icao == icao_code:
            encontrado = True
        elif not encontrado:
            i = i + 1

    if not encontrado:
        airport_data = Airport(airport.icao, airport.latitude, airport.longitude)
        airports.append(airport_data)
        return airports

#Función que quita un aeropuerto a la lista de aeropuertos tomando de argumentos la lista de aeropuertos y el código ICAO del aeropuerto que se desea eliminar.

def RemoveAirport (airports, code):
    encontrado = False
    i = 0
    while not encontrado and i < len(airports):
        if airports[i].icao == code:
            encontrado = True
        elif not encontrado:
            i = i + 1

    if encontrado:
        while i < len(airports) - 1:
            airports[i] = airports[i + 1]
            i = i + 1

        airports.pop(i)

    else:
        messagebox.showinfo("Información", "El aeropuerto no estaba en la lista.")

#Creamos un gráfico de los aeropuertos Schengen y no Schengen.

def PlotAirports(airports):
    schengen_airports = 0
    not_schengen_airports = 0
    i = 0
    while i < len(airports):
        if IsSchengenAirport(airports[i].icao):
            schengen_airports = schengen_airports + 1
        else:
            not_schengen_airports = not_schengen_airports + 1
        i = i + 1

    return schengen_airports, not_schengen_airports

#Enseñamos los aeropuertos de la lista en Google Earth Pro y separados por colores según si son schengen (amarillo) o no (rojo).

def MapAirports(airports):
    kml_file = open("airports_map.kml", "w")
    kml_file.write('<kml xmlns="http://www.opengis.net/kml/2.2">\n<Document>')

    kml_file.write('\n"<Style id=\"puntoAmarillo\">\n<IconStyle>\n<color>f142FDff</color>\n<scale>1.0</scale>\n </IconStyle>\n</Style>"')
    kml_file.write('\n"<Style id=\"puntoRojo\">\n  <IconStyle>\n    <color>fDC143Cf</color>\n<scale>1.0</scale>\n  </IconStyle>\n</Style>"')
    for airport in airports:
        if IsSchengenAirport(airport.icao):
            kml_file.write("\n<Placemark> <name>" + airport.icao + "</name> <styleUrl>#puntoAmarillo</styleUrl> <Point> <coordinates> " + str(airport.longitude) + "," + str(airport.latitude) + " </coordinates> </Point> </Placemark>")
        else:
            kml_file.write("\n<Placemark> <name>" + airport.icao + "</name> <styleUrl>#puntoRojo</styleUrl> <Point> <coordinates> " + str(airport.longitude) + "," + str(airport.latitude) + " </coordinates> </Point> </Placemark>")
    kml_file.write('</Document>\n</kml>')
    kml_file.close()
    os.startfile("airports_map.kml")

# Función para conseguir un aeropuerto de la lista de aeropuertos solo poniendo el código ICAO.

def GetAirport(airports, icao_code):
    i = 0
    encontrado = False
    while not encontrado and i < len(airports):
        if airports[i].icao == icao_code:
            encontrado = True
        else:
            i = i + 1
    if encontrado:
        return airports[i]
    else:
        return None


def examen():
    examen = []
    file = open("Airports.txt", "r")
    lines = file.readlines()
    file.close()

    for i in range(1, len(lines)):
        line = lines[i].split()
        icao = line[0]
        lat  = line[1]   # Ej: "N635906"
        lon  = line[2]   # Ej: "E0041307"

        lat_ok = False
        lon_ok = False
        # Condición: latitud empieza por N seguida de dígito par,
        #            longitud empieza por E seguida de dígito impar.
        if lat[0] == 'N' and int(lat[1]) % 2 == 0:
            lat_ok = True
        if lon[0] == 'E' and int(lon[1]) % 2 == 1:
            lon_ok = True

        if lat_ok and lon_ok:
            examen.append([icao, lat, lon])

    return examen