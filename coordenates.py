
import pyautogui
import time
import tkinter as tk
import queue
import ctypes
from datetime import datetime
from pynput import keyboard

marcado = False
cola_marcas = queue.Queue()

# Dimensiones del escritorio virtual
user32 = ctypes.windll.user32

try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    pass

SM_XVIRTUALSCREEN = 76
SM_YVIRTUALSCREEN = 77
SM_CXVIRTUALSCREEN = 78
SM_CYVIRTUALSCREEN = 79

x_virtual = user32.GetSystemMetrics(SM_XVIRTUALSCREEN)
y_virtual = user32.GetSystemMetrics(SM_YVIRTUALSCREEN)
ancho = user32.GetSystemMetrics(SM_CXVIRTUALSCREEN)
alto = user32.GetSystemMetrics(SM_CYVIRTUALSCREEN)

# Ventana principal
root = tk.Tk()
root.withdraw()

# Capa transparente
overlay = tk.Toplevel(root)
overlay.overrideredirect(True)
overlay.attributes("-topmost", True)
overlay.configure(bg="white")
overlay.wm_attributes("-transparentcolor", "white")

overlay.geometry(
    f"{ancho}x{alto}+{x_virtual}+{y_virtual}"
)

canvas = tk.Canvas(
    overlay,
    bg="white",
    highlightthickness=0,
    width=ancho,
    height=alto
)

canvas.pack(fill="both", expand=True)


def on_press(key):
    global marcado

    # Registrar coordenadas con Ctrl
    if key in (keyboard.Key.ctrl_l, keyboard.Key.ctrl_r):

        if not marcado:
            marcado = True

            x, y = pyautogui.position()

            timestamp = datetime.now().strftime(
                "%H:%M:%S.%f"
            )[:-3]

            print(
                f"\n[{timestamp}] MARCA -> X: {x} Y: {y}"
            )

            cola_marcas.put((x, y))

    # Borrar todos los dibujos con R
    elif hasattr(key, "char") and key.char:

        if key.char.lower() == "r":
            cola_marcas.put("BORRAR")


def on_release(key):
    global marcado

    if key in (keyboard.Key.ctrl_l, keyboard.Key.ctrl_r):
        marcado = False


def procesar_marcas():

    while not cola_marcas.empty():

        dato = cola_marcas.get()

        # Limpiar pantalla
        if dato == "BORRAR":
            canvas.delete("all")
            print("\nDibujos eliminados.")
            continue

        x, y = dato

        px = x - x_virtual
        py = y - y_virtual

        # Punto rojo exacto
        canvas.create_oval(
            px - 5,
            py - 5,
            px + 5,
            py + 5,
            fill="black",
            outline="black",
            width=1
        )

        # Coordenadas sin hora
        canvas.create_text(
            px + 12,
            py - 18,
            text=f"X: {x}  Y: {y}",
            fill="green",
            font=("Arial", 15, "bold"),
            anchor="w"
        )

    root.after(20, procesar_marcas)


# Listener
listener = keyboard.Listener(
    on_press=on_press,
    on_release=on_release
)

listener.start()

print("Mueve el mouse para ver coordenadas.")
print("Ctrl = Guardar marca.")
print("R = Borrar todos los dibujos.")
print("Ctrl+C = Salir.\n")

root.after(20, procesar_marcas)

try:

    while True:

        x, y = pyautogui.position()

        print(
            f"X: {x}  Y: {y}      ",
            end="\r"
        )

        root.update()
        time.sleep(0.05)

except KeyboardInterrupt:

    listener.stop()
    root.destroy()

    print("\nPrograma detenido.")
