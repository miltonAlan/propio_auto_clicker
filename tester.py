
from detectorSonidos import (
    iniciar_detector,
    obtener_deteccion,
    detener_detector
)

import time


# Iniciar el detector en segundo plano
iniciar_detector()

print("Detector de aviones iniciado...")


try:

    while True:

        # Consultar si se detectó un avión
        if obtener_deteccion():

            print("AVION DETECTADO")

            # AQUÍ EJECUTAS TU ACCION
            # ejemplo:
            # hacer_algo()

        # Resto de tu programa
        time.sleep(0.05)


except KeyboardInterrupt:

    print("Deteniendo detector...")

    detener_detector()
