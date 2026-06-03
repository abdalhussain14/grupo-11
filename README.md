# Grupo 11: Abdal Hussain y Sergi Morales

## Versión 1

Primera versión del proyecto. Tiene la funcionalidad de editar y visualizar los aeropuertos guardados, además de poder verlos en Google Earth. Se crea una interfaz con botones y un cuadro de texto para poder ver toda la información.



## Versión 2

Funcionalidad de poder visualizar las llegadas al aeropuerto de Barcelona añadida. Además, mejora en la accesibilidad al abrirse Google Earth directamente al pulsar el botón asignado. Los nuevos botones también se han incorporado en la interfaz.

Link al vídeo:
https://drive.google.com/file/d/1GdJbNmvvFvzw7DresCIN_d72SIqYYOee/view


## Versión 3

Toda la parte del aeropuerto de Barcelona, asignar puertas de embarque a vuelos según ciertos criterios añadida. También incluidos los plots en la interfaz, ya que antes no estaban integrados. Falta hacer lo mismo con los mapas de Google Earth.

Link al vídeo:
https://drive.google.com/file/d/1hCsrn79T5oqKXvmEWfCrKPC7AYvolDuP/view?usp=sharing


## Versión 4

Implementada toda la parte de funcionalidades requeridas para la versión 4 relacionadas con la mezcla de vuelos de llegada y salida + ocupación de puertas por hora.
También hemos realizado una restructuración completa del archivo interface.py para que el código se vea múcho más legible y se pueda trabajar mejor con él. En esta versión final, las cajas de los diferentes aspectos (vuelos, aeropuertos, ocupación de puertas, gráficos, etc) han sido reorganizadas para que cada elemento se adecúe correctamente al espacio disponible. Hemos añadido finalmente los mapas de Google Earth dentro de la interfaz y un filtro en el gráfico de vuelos por aerolínea.

### Funcionalidades extra:
1. Se puede cambiar la interfaz de modo claro a oscuro y viceversa, mediante un botón en la parte izquierda de la interfaz.
2. Tooltips al poner el cursor encima del botón. Esto ayuda a que el usuario que no está familiarizado con el programa entienda que hace cada botón y qué archivos debe abrir.
3. Para cada hora, en el apartado de ocupación de puertas por hora, se ven el número de puertas ocupadas en cada terminal y los vuelos no asignados, cosa que complementa lo que hace el gráfico de PlotDayOccupancy. Además, para que el usuario se haga una mayor idea de la saturación de cada terminal en una hora determinada, en la parte de SATURACIÓN del cajón se muestra la ocupación actual de las terminales en porcentaje: 
T1: [████████░░] 78%  ⚠️     T2: [████░░░░░░] 41% ✅
4. Barras de búsqueda en los cajones de aeropuertos y vuelos con los que, mediante el código ICAO y la matrícula del avión respectivamente, se pueda localizar el aeropuerto o el avión deseado (teniendo en cuenta que un avión puede tener varios vuelos el mismo día).
5. Dashboard de estadísticas — Al pulsar el botón del dashboard, el panel de gráficos muestra 6 tarjetas con métricas calculadas de los datos: total de vuelos del día, hora punta, aerolínea más activa, % vuelos Schengen, vuelo de mayor distancia y hora con más puertas ocupadas.

Link al vídeo:
https://drive.google.com/file/d/1Gio90GCrM4219bWvxPmOkL3_erOXTJ0y/view?usp=sharing
