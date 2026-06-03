from aircraft import *
from LEBL import *
# Prueba LoadDepartures
# salidas = LoadDepartures("Departures.txt")
# for salida in salidas:
#    print(f"ID: {salida.id} Airline: {salida.airline} Origen: {salida.origin} Hora llegada: {salida.landing_time} Destino: {salida.destination} Hora salida: {salida.departure_time}")

# Prueba MergeMovements
# llegadas = LoadArrivals("Arrivals.txt")
# salidas = LoadDepartures("Departures.txt")
# aviones = MergeMovements(llegadas, salidas)
# for avion in aviones:
    # print(f"ID: {avion.id} Airline: {avion.airline} Origen: {avion.origin} Hora llegada: {avion.landing_time} Destino: {avion.destination} Hora salida: {avion.departure_time}")

# Prueba NightAircraft
# llegadas = LoadArrivals("Arrivals.txt")
# salidas = LoadDepartures("Departures.txt")
# aviones = MergeMovements(llegadas, salidas)
# aviones_nocturnos = NightAircraft(aviones)
# for avion in aviones_nocturnos:
#     print(f"ID: {avion.id} Airline: {avion.airline} Origen: {avion.origin} Hora llegada: {avion.landing_time} Destino: {avion.destination} Hora salida: {avion.departure_time}")

# # Prueba AssignNightGates y FreeGate

# # 1. Cargar estructura del aeropuerto
# bcn = LoadAirportStructure("Terminals.txt")
#
# # 2. Cargar y mergear vuelos
# llegadas = LoadArrivals("Arrivals.txt")
# salidas  = LoadDepartures("Departures.txt")
# aviones  = MergeMovements(llegadas, salidas)
#
# # 3. Obtener night aircraft
# nocturnos = NightAircraft(aviones)
# print(f"Night aircraft encontrados: {len(nocturnos)}")
#
# # 4. Asignar puertas
# AssignNightGates(bcn, nocturnos)
#
# # 5. Verificar con GateOccupancy
# ocupacion = GateOccupancy(bcn)
# print(ocupacion)
# puertas_ocupadas = []
# for g in ocupacion:
#     if g[1] == "Ocupado":
#         puertas_ocupadas.append(g)
#
# print(f"Puertas ocupadas tras AssignNightGates: {len(puertas_ocupadas)}")
# print(f"Coincide con night aircraft: {len(puertas_ocupadas) == len(nocturnos)}")
#
# # 6. Mostrar qué puerta tiene cada night aircraft
# for puerta in puertas_ocupadas:
#     print(f"  Puerta: {puerta[0]} | ID avión: {puerta[2]}")
#
# # 7. Liberamos una gate y comprobamos que efectivamente se libera
# FreeGate(bcn, "ECMFN")
# print(GateOccupancy(bcn))


# # Prueba AssignGatesAtTime
# bcn = LoadAirportStructure("Terminals.txt")
# llegadas = LoadArrivals("Arrivals.txt")
# salidas = LoadDepartures("Departures.txt")
# aviones = MergeMovements(llegadas, salidas)
#
# # Estado inicial: asignamos puertas a los night aircraft
# nocturnos = NightAircraft(aviones)
# AssignNightGates(bcn, nocturnos)
#
# # Escogemos una hora para probar
# hora = "07:00"
# current_hour = int(hora.split(":")[0])
#
# # Contamos cuántos aviones deberían salir antes de esa hora
# deberian_liberarse = 0
# for aircraft in aviones:
#     if aircraft.departure_time != "":
#         if int(aircraft.departure_time.split(":")[0]) < current_hour:
#             deberian_liberarse = deberian_liberarse + 1
#
# # Contamos cuántos aviones deberían llegar en esa hora
# deberian_asignarse = 0
# for aircraft in aviones:
#     if aircraft.landing_time != "":
#         if int(aircraft.landing_time.split(":")[0]) == current_hour:
#             deberian_asignarse = deberian_asignarse + 1
#
# print(f"Aviones que deberían liberar puerta antes de {hora}: {deberian_liberarse}")
# print(f"Aviones que deberían recibir puerta en {hora}: {deberian_asignarse}")
#
# # Ejecutamos la función
# no_asignados = AssignGatesAtTime(bcn, aviones, hora)
# print(f"Aviones no asignados por falta de puertas: {no_asignados}")
#
# # Verificamos que los aviones que aterrizaron en esa hora tienen puerta
# ocupacion = GateOccupancy(bcn)
# asignados_en_hora = 0
# for aircraft in aviones:
#     if aircraft.landing_time != "":
#         if int(aircraft.landing_time.split(":")[0]) == current_hour:
#             for gate in ocupacion:
#                 if gate[2] == aircraft.id:
#                     asignados_en_hora = asignados_en_hora + 1
#
# print(f"Aviones con puerta asignada tras la llamada: {asignados_en_hora}")
# print(f"Resultado correcto: {asignados_en_hora + no_asignados == deberian_asignarse}")

# Prueba PlotDayOccupancy
bcn = LoadAirportStructure("Terminals.txt")
llegadas = LoadArrivals("Arrivals.txt")
salidas = LoadDepartures("Departures.txt")
vuelos = MergeMovements(llegadas, salidas)
PlotDayOccupancy(bcn, vuelos)