from aircraft import *
from airport import *
airports = LoadAirports("Airports.txt")
aircrafts = LoadArrivals("Arrivals.txt")
MapFlights(aircrafts, airports)