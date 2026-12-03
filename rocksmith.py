import subprocess

import pyautogui
from pynput import keyboard
from datetime import datetime
import threading
import time
import threading
import tkinter as tk
import os
import time

def log(action):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {action}")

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

def kill():
    comando = 'taskkill /f /im "Rocksmith2014.exe"'
    subprocess.run(comando, shell=True)


def reset():
    os.system('taskkill /f /im "Rocksmith2014.exe"')
    time.sleep(2)

    pyautogui.click(462, 1064)

direccion_pendiente = None

def on_press(key):
    global direccion_pendiente

    try:
        tecla = key.char.lower()
    except AttributeError:
        return

    # Incremento / decremento individual
    if tecla in ['+', '-']:
        log(f"{tecla} - secuencia simbolo")
        speed(tecla)
        direccion_pendiente = None
        return

    # Seleccionar dirección
    if tecla == 'w':
        direccion_pendiente = '+'
        log("W - esperando cantidad")
        return

    if tecla == 's':
        direccion_pendiente = '-'
        log("S - esperando cantidad")
        return

    # Detectar número posterior
    if direccion_pendiente is not None and tecla in '123456789':
        cantidad = int(tecla)

        log(f"{direccion_pendiente} - {cantidad} niveles")
        speed(direccion_pendiente, cantidad)

        direccion_pendiente = None
        return

    # Kill
    if tecla == 'k':
        log("k - kill")
        kill()
        return

    # Reset
    if tecla == 'r':
        log("r - reset")
        reset()
        return

with keyboard.Listener(on_press=on_press) as listener:
    listener.join()
