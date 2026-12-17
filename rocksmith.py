
import subprocess
import pyautogui
from pynput import keyboard
from datetime import datetime
import threading
import time
import tkinter as tk
import os
import ctypes

# ==========================================
# VARIABLES GLOBALES
# ==========================================

ventana = None
direccion_pendiente = None
root = None

import pyautogui

def mute_speaker():
    pyautogui.press('volumemute')
    log("SPEAKER MUTED / UNMUTED")

import ctypes
import os


def apagar_windows():
    respuesta = ctypes.windll.user32.MessageBoxW(
        0,
        "Apaga el ampli mmv",
        "APAGADO DE WINDOWS",
        0x40 | 0x01  # Icono información + botones OK/Cancel
    )

    if respuesta == 1:  # OK
        os.system("shutdown /s /f /t 0")


# ==========================================
# RECTANGULO NEGRO - F2
# ==========================================

def dont_pay_attention():
    global ventana

    if ventana is not None:
        ventana.destroy()
        ventana = None
        log("Rectangulo negro destruido")
        return

    ventana = tk.Toplevel(root)
    ventana.overrideredirect(True)
    ventana.configure(bg="#000000")
    ventana.geometry("374x565+1545+0")

    ventana.update_idletasks()

    # Obtener el identificador de la ventana principal real
    hwnd = ctypes.windll.user32.GetAncestor(
        ventana.winfo_id(), 2
    )

    # Estilos de Windows
    GWL_EXSTYLE = -20
    WS_EX_TOPMOST = 0x00000008
    WS_EX_LAYERED = 0x00080000
    WS_EX_TOOLWINDOW = 0x00000080

    estilos = ctypes.windll.user32.GetWindowLongW(
        hwnd, GWL_EXSTYLE
    )

    estilos |= WS_EX_TOPMOST | WS_EX_LAYERED | WS_EX_TOOLWINDOW

    ctypes.windll.user32.SetWindowLongW(
        hwnd, GWL_EXSTYLE, estilos
    )

    # Opacidad absoluta
    ctypes.windll.user32.SetLayeredWindowAttributes(
        hwnd, 0, 255, 0x02
    )

    # Forzar posición superior
    HWND_TOPMOST = -1
    SWP_NOMOVE = 0x0002
    SWP_NOSIZE = 0x0001
    SWP_SHOWWINDOW = 0x0040

    def mantener_arriba():
        if ventana is None:
            return

        ctypes.windll.user32.SetWindowPos(
            hwnd,
            HWND_TOPMOST,
            0, 0, 0, 0,
            SWP_NOMOVE | SWP_NOSIZE | SWP_SHOWWINDOW
        )

        ventana.after(500, mantener_arriba)

    mantener_arriba()

    log("Rectangulo negro creado")
    
def toggle_rectangulo():
    dont_pay_attention()


# ==========================================
# LOG
# ==========================================

def log(action):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {action}")


# ==========================================
# SPEED
# ==========================================

def speed(simbolo, cantidad=1):
    espera = 0.8

    pyautogui.press('space')
    time.sleep(espera)

    pyautogui.press('down')
    time.sleep(espera)

    pyautogui.press('down')
    time.sleep(espera)

    for _ in range(cantidad):
        pyautogui.press('right' if simbolo == '+' else 'left')

    time.sleep(espera)
    pyautogui.press('up')
    time.sleep(espera)

    pyautogui.press('up')
    time.sleep(espera)

    pyautogui.press('space')


def music_n_guitar(tecla, cantidad):

    espera = 0.8

    # Determinar dirección
    direccion = 'right' if tecla in ['e', 'r'] else 'left'

    # 1. Abrir menú
    pyautogui.press('esc')
    time.sleep(espera)

    # 2. Presionar abajo 4 veces
    for _ in range(4):
        pyautogui.press('down')
        time.sleep(espera)

    # 3. Entrar al menú
    pyautogui.press('enter')
    time.sleep(1.5)

    # 4. Ajustar volumen
    if tecla in ['r', 'f']:
        # Guitarra: bajar una posición
        pyautogui.press('down')
        time.sleep(espera)

    # Izquierda o derecha según tecla y cantidad
    for _ in range(cantidad):
        pyautogui.press(direccion) 
    time.sleep(espera)

    if tecla in ['r', 'f']:
        # Guitarra: subir una posición
        pyautogui.press('up')
        time.sleep(espera)

    # 5. Salir del menú
    pyautogui.press('esc')
    time.sleep(espera)

    # 6. Navegar hacia arriba cuatro veces
    for _ in range(4):
        pyautogui.press('up')
        time.sleep(espera)

    # 7. Confirmar
    pyautogui.press('enter')
    time.sleep(1)
    pyautogui.press('enter')


# ==========================================
# KILL
# ==========================================

def kill():
    comando = 'taskkill /f /im "Rocksmith2014.exe"'
    subprocess.run(comando, shell=True)


# ==========================================
# RESET
# ==========================================

def reset():
    os.system('taskkill /f /im "Rocksmith2014.exe"')
    time.sleep(2)

    pyautogui.click(462, 1064)


# ==========================================
# LISTENER DEL TECLADO
# ==========================================



def on_press(key):
    global direccion_pendiente

    if key == keyboard.Key.f12:
        apagar_windows()
        return

    # F2: mostrar / destruir rectangulo
    if key == keyboard.Key.f2:
        root.after(0, toggle_rectangulo)
        return


    try:
        tecla = key.char.lower()
    except AttributeError:
        return

    if tecla == "'":
        mute_speaker()
        return

    # Incremento / decremento individual
    if tecla in ['+', '-']:
        log(f"{tecla} - secuencia simbolo")
        threading.Thread(target=speed, args=(tecla,), daemon=True).start()
        direccion_pendiente = None
        return

    # Detectar primero la cantidad
    if tecla in '0123456789':
        direccion_pendiente = int(tecla)
        if direccion_pendiente == 0:
            direccion_pendiente = 10
        log(f"{tecla} - esperando direccion")
        return

    # Seleccionar dirección de velocidad
    if tecla in ['w', 's'] and direccion_pendiente is not None:

        direccion = '+' if tecla == 'w' else '-'

        log(f"{direccion} - {direccion_pendiente} niveles")

        threading.Thread(
            target=speed,
            args=(direccion, direccion_pendiente),
            daemon=True
        ).start()

        direccion_pendiente = None
        return

    # Ajustar volumen del juego o guitarra
    if tecla in ['e', 'd', 'r', 'f'] and direccion_pendiente is not None:

        log(f"{tecla.upper()} - {direccion_pendiente} niveles")

        threading.Thread(
            target=music_n_guitar,
            args=(tecla, direccion_pendiente),
            daemon=True
        ).start()

        direccion_pendiente = None
        return

    # Reset con K
    if tecla == 'k':
        log("k - reset")
        threading.Thread(target=reset, daemon=True).start()
        direccion_pendiente = None
        return



# ==========================================
# INICIO DEL PROGRAMA
# ==========================================

root = tk.Tk()
root.withdraw()

listener = keyboard.Listener(on_press=on_press)
listener.start()

log("Programa iniciado. F2 - Rectangulo negro")

root.mainloop()
