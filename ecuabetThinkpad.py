import pyautogui
import pyperclip
import pandas as pd
import time
from pynput import keyboard
from datetime import datetime
from detectorSonidos import (
    iniciar_detector,
    obtener_deteccion,
    detener_detector
)

###############
# parametros temporales zoom 50% y pegado lo mas posible a la derecha
# copiar valor de dom # copy(parseFloat(document.querySelector(".result-multiplier").innerText))
# new list copy([...document.querySelector("div.stats.dropdown .payouts-block").querySelectorAll("*")].map(e => e.innerText).filter(t => /^\d+(\.\d+)?x?$/.test(t)))

# Historial de datos
historial = []
historial_distribucion = []
# Rangos de distribución
bins = [0, 1.5, 2, 3, 5, 10, 20, 50, 100]

def bet():
    pyautogui.moveTo(1573, 734)
    pyautogui.click()

def bet2():
    pyautogui.moveTo(3115, 555)
    pyautogui.click()



def data_intake():
    pasos = [
        ("dead point click", (3000, 1050)),
        #("label: Apuestas", (1589, 767)),
        #("label: Anterior", (1656, 769)),
        ("dev tools", (1735, 1006)),
    ]

    for nombre, (x, y) in pasos:
        pyautogui.moveTo(x, y)
        pyautogui.click()
                
        if nombre == "dev tools":
            #time.sleep(0.2)
            pyautogui.press("up")
            pyautogui.press("enter")

    # pyautogui.moveTo(1025, 400)


import pandas as pd
from datetime import datetime
import winsound


def actualizar_distribucion():

    if len(historial) == 0:
        return

    # ============================
    # SOLO ULTIMAS 15 JUGADAS
    # ============================

    ultimas = historial[-10:]


    df = pd.DataFrame(
        ultimas,
        columns=["multiplicador"]
    )


    total = len(df)



    # ============================
    # CLASIFICACION
    # ============================

    menores2 = (
        df["multiplicador"] < 2
    ).sum()


    mayores2 = (
        df["multiplicador"] >= 2
    ).sum()


    grandes = (
        df["multiplicador"] >= 10
    ).sum()



    probMenor = menores2 / total * 100

    probMayor = mayores2 / total * 100

    probBig = grandes / total * 100

    # ============================
    # GUARDAR DISTRIBUCION
    # ============================

    patron_distribucion = (
        f"{probMenor:.0f},"
        f"{probMayor:.0f},"
        f"{probBig:.0f}"
    )


    if (
        len(historial_distribucion) > 0
        and historial_distribucion[-1].replace(" 🔁", "") == patron_distribucion
    ):
        patron_distribucion += " 🔁"

    historial_distribucion.append(patron_distribucion)

    # Contar repeticiones consecutivas del mismo patrón
    repeticiones = 0
    patron_base = patron_distribucion.replace(" 🔁", "")

    for patron in reversed(historial_distribucion):
        if patron.replace(" 🔁", "") == patron_base:
            repeticiones += 1
        else:
            break

    # Si se repite 3 o más veces seguidas
    if repeticiones >= 3:
        winsound.Beep(1200, 400)  # Frecuencia 1200 Hz durante 400 ms

    # Mantener solo las últimas 10 distribuciones
    if len(historial_distribucion) > 10:
        historial_distribucion.pop(0)
    # ============================
    # RACHA ACTUAL BAJA
    # ============================

    racha_baja = 0

    for valor in reversed(historial):

        if valor < 2:
            racha_baja += 1
        else:
            break



    # ============================
    # INDICE DE POSIBLE BIG
    # ============================
    # Esto NO predice Aviator.
    # Solo mide saturacion de bajas.

    indice_big = 0


    if racha_baja >= 5:
        indice_big += 20

    if probMenor >= 70:
        indice_big += 20

    if probBig < 10:
        indice_big += 20

    if mayores2 < menores2:
        indice_big += 20


    if indice_big > 70:
        señal = "🟢 ZONA ESTADISTICA INTERESANTE"
    
    elif indice_big > 40:
        señal = "🟡 POSIBLE CAMBIO DE DISTRIBUCION"

    else:
        señal = "🔴 SIN INDICIOS"

    # ============================
    # RESULTADO
    # ============================

    print(
        f"Ultimas {total} jugadas:"
    )

    print(ultimas)
    print("\nGRAFICO DE JUGADAS")
    print("==================")
    """
    for valor in historial:

        barras = "*" * max(1, int(valor * 2))

        print(f"{barras:<40} {valor:.2f}x") 
        """
    for i, patron in enumerate(historial_distribucion, 1):
        print(f"➜ {patron}")
        
   # print(
    #    "Señal:",
     #   señal
    #)

def log(action):

    print(
        f"[{datetime.now().strftime('%H:%M:%S')}] {action}"
    )



import threading
import time


def on_press(key):

    try:

        if key == keyboard.Key.f6:
            bet()

        if key == keyboard.KeyCode.from_char('c'):
            bet2()

        if key == keyboard.Key.f2:

            data_intake()
            texto = pyperclip.paste()

            try:
                valor = float(texto)

                historial.append(valor)

                print(f"Nuevo dato: {valor}")

                actualizar_distribucion()

            except:
                print("No se pudo convertir:", texto)

    except Exception as e:
        print(e)


# ============================
# DETECTOR DE AVIONES
# ============================

def escuchar_aviones():

    try:

        while True:

            if obtener_deteccion():

                print("AVION DETECTADO")

                data_intake()
                time.sleep(0.2)
                texto = pyperclip.paste()

                try:
                    valor = float(texto)

                    historial.append(valor)

                    print(f"Nuevo dato: {valor}")

                    actualizar_distribucion()

                except:
                    print("No se pudo convertir:", texto)

            time.sleep(0.05)

    except Exception as e:
        print("Error detector:", e)


# ============================
# INICIAR DETECTOR
# ============================

iniciar_detector()

thread_avion = threading.Thread(
    target=escuchar_aviones,
    daemon=True
)

thread_avion.start()

print("Detector de aviones iniciado")


# ============================
# LISTENER DEL TECLADO
# ============================

try:

    with keyboard.Listener(on_press=on_press) as listener:
        listener.join()

except KeyboardInterrupt:

    print("Deteniendo detector...")

    detener_detector()
