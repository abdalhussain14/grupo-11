#Para poder enseñar mensajes de error o de información, usamos la función messagebox de tkinter.

from tkinter import messagebox

from airport import IsSchengenAirport

from aircraft import NightAircraft
import matplotlib.pyplot as pyplot


#Empezamos creando las clases que usaremos para las terminales.

#La clase BarcelonaAP define el aeropuerto y sus terminales.

class BarcelonaAP:
    def __init__(self, code):
        self.code = code
        self.terminals = []

#La clase Terminal nos permite definir cada terminal, con sus áreas y sus aerolíneas correspondientes.

class Terminal:
    def __init__(self, name, boarding_areas_list, airlines_list):
        self.name = name
        self.boardingAreas = boarding_areas_list
        self.airlines = airlines_list

#La clase BoardingArea define cada área con sus puertas.

class BoardingArea:
    def __init__(self, name=""):
        self.name = name
        self.isSchengen = False
        self.gates = []

#La clase Gate nos dirá el estado de cada puerta.

class Gate:
    def __init__(self, name: str, occupancy: bool, aircraft_id=""):
        self.name = name
        self.occupancy = occupancy
        self.aircraft_id = aircraft_id

#A partir de un objeto de clase BoardingArea, los gates iniciales y finales y un prefijo, asigna las gates a la BA con el prefijo + número de gate. Ej: G1, G2, G3, G4

def SetGates(area, init_gate, end_gate, prefix):
    if end_gate > init_gate:
        ba_gates = []
        gate_number = init_gate
        while gate_number != (end_gate + 1):
            gate = Gate(prefix + str(gate_number), False)
            ba_gates.append(gate)
            gate_number = gate_number + 1
        area.gates = ba_gates
    else:
        messagebox.showinfo("Error", "El gate final no puede ser inferior al gate inicial.")

#Dada una terminal (objeto) y su nombre, lee información del archivo con las aerolíneas de esa terminal y actualiza la lista de aerolíneas de la terminal (con el código de la aerolínea). Si la terminal ya tenía una lista de aerolíneas, se cambiará. Si el archivo no existe, sale un error.

def LoadAirlines(terminal, t_name):
    try:
        airlines = []
        file = open(f"{t_name}_Airlines.txt", "r")
        line = file.readline()
        while line != "":
            icao_airline= line.split("\t")[-1].split("\n")[0]
            airlines.append(icao_airline)
            line = file.readline()
        terminal.airlines = airlines
        file.close()
    except FileNotFoundError:
        messagebox.showinfo("Error", "Formato de fichero de aerolíneas por terminal incorrecto.")


"""
Lee el archivo de estructura del aeropuerto (p.ej. Terminals.txt) y devuelve
un objeto BarcelonaAP completamente construido a partir del formato del archivo: terminales, boarding areas,
gates (con SetGates) y aerolíneas (con LoadAirlines).
Pone los nombres de las terminales, boarding areas y gates. También añade la lista de aerolíneas a cada terminal con la función LoadAirlines y cada boarding area la asigna como
Schengen o no Schengen en función de los datos del archivo de estructura del aeropuerto.

Si el archivo no existe devuelve None.
"""

def LoadAirportStructure(filename):
    try:
        f = open(filename, "r")
        lines = []
        for l in f.readlines():
            l = l.strip()  # elimina espacios y saltos de línea (\n)
            if l != "":  # descarta líneas vacías
                lines.append(l)
        f.close()

        # --- Línea 1: código del aeropuerto y número de terminales [LEBL 2 terminals] ---
        first_line = lines[0].split()
        airport_code = first_line[0]  # "LEBL"
        num_terminals = int(first_line[1])  # 2

        bcn = BarcelonaAP(airport_code)

        line_index = 1  # cursor sobre la lista de líneas

        for _ in range(num_terminals):
            # --- Línea de cabecera de terminal ---
            # Ejemplo: "Terminal T1     5 boarding areas"
            terminal_parts = lines[line_index].split()
            terminal_name = terminal_parts[1]  # "T1"
            num_areas = int(terminal_parts[2])  # 5
            line_index += 1

            terminal = Terminal(terminal_name, [], [])

            for _ in range(num_areas):
                # --- Línea de boarding area ---
                # Ejemplo: "Area A Schengen     Gates 1 - 11"
                # Ejemplo: "Area D non-Schengen Gates 1 - 11"
                area_parts = lines[line_index].split()
                line_index += 1

                area_name = area_parts[1]  # "A", "B", …
                schengen_token = area_parts[2]  # "Schengen" o "non-Schengen"
                # Los números de gate están al final, separados por " - "
                init_gate = int(area_parts[-3])  # penúltimo antes de "-" y el final
                end_gate = int(area_parts[-1])

                area = BoardingArea(terminal_name + area_name)  # "T1C" en vez de "C"
                area.isSchengen = (schengen_token == "Schengen")

                gate_prefix = terminal_name + area_name + "G"
                SetGates(area, init_gate, end_gate, gate_prefix)  # "T1CG" en vez de "G"
                terminal.boardingAreas.append(area)

            # Cargar aerolíneas para esta terminal (archivo T1_Airlines.txt, etc.)
            LoadAirlines(terminal, terminal_name)

            bcn.terminals.append(terminal)

        return bcn
    except FileNotFoundError:
        messagebox.showinfo("Error", f"El archivo '{filename}' no existe.")
        return None

"""
A partir de un objeto de la clase BarcelonaAP, devuelve una lista con todas las gates de este en este formato: [gate.name, gate_status, gate.aircraft_id]. Si la gate no tiene ninguna aeronave status será Libre y aircraft.id será un string vacio.
Ejemplo de gate: ['T1AG3', 'Ocupado', 'ECMKN']
"""

def GateOccupancy(bcn):
    gates = []
    for terminal in bcn.terminals:
        for boarding_area in terminal.boardingAreas:
            for gate in boarding_area.gates:
                if gate.occupancy:
                    gate_status = "Ocupado"
                else:
                    gate_status = "Libre"
                gates.append([gate.name, gate_status, gate.aircraft_id])
    return gates

# A partir de una terminal (clase Terminal) y el código de una aerolínea (ejemplo: IBE), devuelve verdadero o falso dependiendo si la aerolínea está en la lista de aerolíneas de esa terminal.
def IsAirlineInTerminal (terminal, name):
    encontrado = False
    i = 0
    while not encontrado and i < len(terminal.airlines):
        if terminal.airlines[i] == name:
            encontrado = True
        else:
            i = i + 1
    if encontrado:
        result = True
    else:
        result = False
    return result
    '''Falta poner las restricciones'''

# A partir de un objeto de clase BarcelonaAP y el código de una aerolínea, devuelve el nombre de la terminal donde opera la aerolínea, en caso de que haya alguna. En caso contrario devuelve un string vacío.
def SearchTerminal (bcn, name):
    encontrado = False
    i = 0
    while not encontrado and i < len(bcn.terminals):
        if IsAirlineInTerminal(bcn.terminals[i], name):
            encontrado = True
        else:
            i = i + 1
    if encontrado:
        terminal_name = bcn.terminals[i].name
    else:
        terminal_name = ""
    return terminal_name

"""
Dado un objeto de clase BarcelonaAP y un objeto de clase Aircraft, esta función mira la primera gate que no està ocupada en el BoardingArea correcto.
Para determinar cual es el BoardingArea correcto, comprueba lo siguiente:
- La aerolínea esta incluída en la lista de aerolíneas de la terminal. Con la función SearchTerminal.
- La BoardingArea es Schengen o no Schengen en función del aeropuerto de origen.
En el caso de que se cumplan estas condiciones, asignará en la primera gate disponible el avión, cambiando el boolean de ocuppancy y el ID del vuelo. En caso contrario, saldrá un error.
IMP: Si se asigna la puerta la función devuelve True, si no se asigna una puerta devuelve False.
"""

def AssignGate(bcn, aircraft):
    terminal_name = SearchTerminal(bcn, aircraft.airline)
    if terminal_name == "":
        print("No hay ninguna terminal en la que opere esta aerolínea:", aircraft.airline)
    else:
        # Encontramos el objeto terminal
        terminal = None
        i = 0
        while i < len(bcn.terminals) and terminal is None:
            if bcn.terminals[i].name == terminal_name:
                terminal = bcn.terminals[i]
            else:
                i = i + 1

        # Determinamos si el vuelo necesita zona Schengen o no, dependiendo si el aeropuerto de origen o de destino són Schengen o no
        if aircraft.origin != "":
            needs_schengen = IsSchengenAirport(aircraft.origin)
        else:
            needs_schengen = IsSchengenAirport(aircraft.destination)

        # Buscamos la primera gate libre en el boarding area correcto
        gate_assigned = False
        i = 0
        while not gate_assigned and i < len(terminal.boardingAreas):
            area = terminal.boardingAreas[i]
            if area.isSchengen == needs_schengen:
                i2 = 0
                while not gate_assigned and i2 < len(area.gates):
                    if not area.gates[i2].occupancy:
                        area.gates[i2].occupancy = True
                        area.gates[i2].aircraft_id = aircraft.id
                        gate_assigned = True
                    else:
                        i2 = i2 + 1
            i = i + 1
        if gate_assigned:
            resultado = True
        else:
            resultado = False
            if needs_schengen:
                tipo = "Schengen"
            else:
                tipo = "no Schengen"
            print("Error", f"No hay gates {tipo} disponibles.")
        return resultado
"""
Función que, a partir de un objeto de clase BarcelonaAP y una lista de aviones, asigna una puerta de embarque a cada avión de la lista (mediante la función AssignGate)
sólo si el avión reúne la siguiente condición:
- Que sea sólo de salida, es decir, que no tenga datos de llegada.
"""
def AssignNightGates(bcn, aircrafts):
    if aircrafts == []:
        print("ERROR LEBL.py: AssignNightGates. La lista de aviones de entrada está vacía.")
    else:
        for aircraft in aircrafts:
            if aircraft.landing_time == "" and aircraft.departure_time != "":
                AssignGate(bcn, aircraft)

"""
Función que recibe un objeto de clase BarcelonaAP y la id de una aeronave. Libera la puerta de embarque en la que está la aeronave.
Si la aeronave no se encuentra en ninguna puerta sale un error.
"""
def FreeGate (bcn, id):
    encontrado = False
    #Encontramos la gate donde se encuentra la aeronave
    for terminal in bcn.terminals:
        for boarding_area in terminal.boardingAreas:
            for gate in boarding_area.gates:
                if gate.aircraft_id == id:
                    # Liberamos la gate que contiene la aeronave
                    encontrado = True
                    gate.aircraft_id = ""
                    gate.occupancy = False
    if not encontrado:
        print(f"La aeronave {id} no se encuentra asignada en ninguna puerta de embarque.")

"""
Recibe un objeto BarcelonaAP, una lista de aviones y una hora exacta (formato hh:mm).
Primero libera las puertas de los aviones que ya han salido antes de esa hora.
Luego asigna puertas a los aviones que aterrizan en el intervalo de una hora a partir de la hora recibida.
Devuelve el número de aviones que no han podido ser asignados por falta de puertas disponibles.
"""

def AssignGatesAtTime(bcn, aircrafts, time):
    no_asignados = 0
    current_hour = int(time.split(":")[0])

    # Liberamos las puertas de los aviones que ya han salido antes de esta hora
    for aircraft in aircrafts:
        if aircraft.departure_time != "":
            if int(aircraft.departure_time.split(":")[0]) < current_hour:
                FreeGate(bcn, aircraft.id)

    # Asignamos puertas a los aviones que aterrizan en esta hora
    for aircraft in aircrafts:
        if aircraft.landing_time != "":
            if int(aircraft.landing_time.split(":")[0]) == current_hour:
                if not AssignGate(bcn, aircraft):
                    no_asignados = no_asignados + 1

    return no_asignados

"""
Recibe un objeto BarcelonaAP y una lista de aviones del día.
El estado inicial de bcn debe corresponder al inicio del día, es decir, solo con los aviones nocturnos asignados.
Genera un gráfico con el número de puertas ocupadas en cada terminal y el número de aviones
no asignados por falta de puertas, para cada hora del día.
"""
def PlotDayOccupancy(bcn, aircrafts):
    # 1. LIMPIEZA TOTAL: Aseguramos que el aeropuerto empieza el día completamente vacío
    for terminal in bcn.terminals:
        for area in terminal.boardingAreas:
            for gate in area.gates:
                gate.occupancy = False
                gate.aircraft_id = ""

    # 2. ESTADO INICIAL (00:00): Obtenemos y asignamos SOLO los aviones que pasan la noche
    nocturnos = NightAircraft(aircrafts)
    AssignNightGates(bcn, nocturnos)

    hours = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23]
    gates_ocupadas_t1 = [0] * 24
    gates_ocupadas_t2 = [0] * 24
    aviones_no_asignados = [0] * 24

    # 3. SIMULACIÓN: Hora por hora
    for i in range(len(hours)):
        no_asignados = AssignGatesAtTime(bcn, aircrafts, f"{hours[i]}:00")
        aviones_no_asignados[i] = no_asignados

        # Encontramos el número de gates ocupadas en la T1 y T2 en esta hora exacta
        for terminal in bcn.terminals:
            for boarding_area in terminal.boardingAreas:
                for gate in boarding_area.gates:
                    if gate.occupancy:
                        if terminal.name == "T1":
                            gates_ocupadas_t1[i] = gates_ocupadas_t1[i] + 1
                        elif terminal.name == "T2":
                            gates_ocupadas_t2[i] = gates_ocupadas_t2[i] + 1

    print("Horas:", hours)
    print("Ocupación T1:", gates_ocupadas_t1)
    print("Ocupación T2:", gates_ocupadas_t2)
    print("Vuelos no asignados:", aviones_no_asignados)

    return hours, gates_ocupadas_t1, gates_ocupadas_t2, aviones_no_asignados

