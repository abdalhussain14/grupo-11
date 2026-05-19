from LEBL import*

LEBL = LoadAirportStructure("Terminals.txt")
"""
for terminal in LEBL.terminals:
    print(terminal.name)
    for ba in terminal.boardingAreas:
        print(ba.name)
        for gate in ba.gates:
            print(gate.name)
"""

"""
for terminal in LEBL.terminals:
    print(terminal.name)
    for boarding_area in terminal.boardingAreas:
        print(boarding_area.name, boarding_area.isSchengen)
        for gate in boarding_area.gates:
            print(gate.name)"""



print(GateOccupancy(LEBL))
