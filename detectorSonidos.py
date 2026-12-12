
import soundcard as sc
import numpy as np
import warnings
import time

from scipy.signal import resample_poly, welch


# ==================================================
# CONFIGURACION
# ==================================================

FRECUENCIA = 48000

DURACION_BLOQUE = 0.25

UMBRAL_SONIDO = 0.008

SILENCIO_FINAL = 0.45

DURACION_MINIMA_AVION = 2.5
DURACION_MAXIMA_AVION = 4.5

SIMILITUD_MINIMA = 0.93

warnings.filterwarnings(
    "once",
    message="data discontinuity in recording"
)


# ==================================================
# VARIABLES
# ==================================================

contador_avion = 0

audio_actual = []

tiempo_silencio = 0

tiempo_evento = 0


# ==================================================
# CAPTURA DE WINDOWS
# ==================================================

speaker = sc.default_speaker()

loopback = sc.get_microphone(
    id=str(speaker.name),
    include_loopback=True
)


# ==================================================
# HUELLA DE AUDIO
# ==================================================

def obtener_huella(audio):

    if audio.ndim > 1:
        audio = np.mean(audio, axis=1)

    if len(audio) < 100:
        return None

    audio = audio / (np.max(np.abs(audio)) + 1e-9)

    audio = resample_poly(audio, 1, 3)

    frecuencias, potencia = welch(
        audio,
        fs=16000,
        nperseg=2048
    )

    bandas = np.geomspace(50, 7500, 128)

    espectro = np.interp(
        bandas,
        frecuencias,
        potencia
    )

    espectro = np.log1p(espectro * 1e8)

    espectro /= np.linalg.norm(espectro) + 1e-9

    segmentos = np.array_split(audio, 32)

    envolvente = np.array([
        np.sqrt(np.mean(segmento ** 2))
        for segmento in segmentos
    ])

    envolvente /= np.linalg.norm(envolvente) + 1e-9

    huella = np.concatenate([
        espectro * 0.75,
        envolvente * 0.25
    ])

    huella /= np.linalg.norm(huella) + 1e-9

    return huella


# ==================================================
# PARAMETROS DE REFERENCIA DEL AVION
# ==================================================

# IMPORTANTE:
# Sin una grabacion original no existe una huella
# espectral real con la que comparar.
#
# Los siguientes filtros utilizan las caracteristicas
# temporales conocidas de tus nueve muestras.


# ==================================================
# DETECTAR AVION
# ==================================================

def reconocer_avion(audio):

    global contador_avion

    audio = np.concatenate(audio, axis=0)

    duracion = len(audio) / FRECUENCIA

    # Filtro de duracion
    if not (
        DURACION_MINIMA_AVION
        <= duracion
        <= DURACION_MAXIMA_AVION
    ):
        return

    huella = obtener_huella(audio)

    if huella is None:
        return

    # No hay huella original almacenada.
    # Se informa la deteccion por criterios temporales.

    contador_avion += 1

    hora = time.strftime("%H:%M:%S")

    print(
        f"[{hora}] POSIBLE AVION"
        f" | Duracion: {duracion:.2f}s"
        f" | Total: {contador_avion}"
    )


# ==================================================
# MONITOREO PRINCIPAL
# ==================================================

def iniciar_detector():

    global audio_actual
    global tiempo_silencio
    global tiempo_evento

    print("=" * 55)
    print("       DETECTOR DE SONIDO AVION")
    print("=" * 55)

    print(f"Dispositivo: {speaker.name}")

    print(f"Frecuencia: {FRECUENCIA} Hz")

    print("Estado: ESCUCHANDO INMEDIATAMENTE")

    print("Filtro de duracion: 2.5 - 4.5 segundos")

    print("Presiona CTRL+C para finalizar.")

    print("=" * 55)

    frames_bloque = int(
        FRECUENCIA * DURACION_BLOQUE
    )

    try:

        with loopback.recorder(
            samplerate=FRECUENCIA
        ) as recorder:

            while True:

                audio = recorder.record(
                    numframes=frames_bloque
                )

                volumen = np.sqrt(
                    np.mean(audio ** 2)
                )

                if volumen > UMBRAL_SONIDO:

                    audio_actual.append(audio)

                    tiempo_silencio = 0

                    tiempo_evento += DURACION_BLOQUE

                elif audio_actual:

                    tiempo_silencio += DURACION_BLOQUE

                    tiempo_evento += DURACION_BLOQUE

                    if tiempo_silencio >= SILENCIO_FINAL:

                        reconocer_avion(audio_actual)

                        audio_actual = []

                        tiempo_silencio = 0

                        tiempo_evento = 0

    except KeyboardInterrupt:

        print("\nMONITOREO FINALIZADO")

        print(f"AVIONES DETECTADOS: {contador_avion}")


# ==================================================
# EJECUTAR
# ==================================================

if __name__ == "__main__":

    iniciar_detector()
