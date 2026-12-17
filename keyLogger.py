
import ctypes
from ctypes import wintypes
from pynput import keyboard
from datetime import datetime


user32 = ctypes.WinDLL("user32", use_last_error=True)

user32.MapVirtualKeyW.argtypes = [wintypes.UINT, wintypes.UINT]
user32.MapVirtualKeyW.restype = wintypes.UINT

user32.ToUnicode.argtypes = [
    wintypes.UINT,
    wintypes.UINT,
    ctypes.POINTER(ctypes.c_ubyte),
    wintypes.LPWSTR,
    ctypes.c_int,
    wintypes.UINT
]
user32.ToUnicode.restype = ctypes.c_int


def get_key_name(key):

    # Primero utilizar el carácter real recibido
    if isinstance(key, keyboard.KeyCode):
        if key.char is not None:
            return key.char

        if key.vk is not None:
            vk = key.vk
            scan = user32.MapVirtualKeyW(vk, 0)

            state = (ctypes.c_ubyte * 256)()
            user32.GetKeyboardState(ctypes.byref(state))

            buffer = ctypes.create_unicode_buffer(8)

            result = user32.ToUnicode(
                vk,
                scan,
                state,
                buffer,
                8,
                0
            )

            if result > 0:
                return buffer.value

            return f"VK_{vk}"

    return str(key).replace("Key.", "")


def on_press(key):

    timestamp = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S.%f"
    )[:-3]

    key_name = get_key_name(key)

    print(
        f"[{timestamp}] KEY_DOWN | Key: '{key_name}'"
    )

    if key == keyboard.Key.esc:
        print("\n[LOGGER] Finalizando registro...")
        return False


if __name__ == "__main__":

    print("=" * 55)
    print("       KEYBOARD LOGGER - UNIT TESTS")
    print("=" * 55)
    print("Registrando teclas...")
    print("Presiona ESC para finalizar.")
    print("=" * 55 + "\n")

    with keyboard.Listener(on_press=on_press) as listener:
        listener.join()

    print("\n[LOGGER] Registro finalizado.")
