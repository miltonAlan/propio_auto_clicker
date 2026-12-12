
import soundcard as sc
import numpy as np
import threading
import queue
import time
import warnings


# ==========================================
# CONFIGURACION
# ==========================================

SAMPLE_RATE = 48000
BLOQUE_SEGUNDOS = 0.25

UMBRAL_RMS = 0.008
SILENCIO_FINAL = 0.45

DURACION_MINIMA_AVION = 2.5
DURACION_MAXIMA_AVION = 4.5


# ==========================================
# VARIABLES INTERNAS
# ==========================================

_eventos_avion = queue.Queue()
_detener = threading.Event()
_thread_detector = None


# Evita repetir advertencias de discontinuidad
warnings.filterwarnings(
    "once",
    message=".*data discontinuity in recording.*"
)


# ==========================================
# DETECTOR INTERNO
# ==========================================

def _escuchar_audio():

    try:
        speaker = sc.default_speaker()

        loopback = sc.get_microphone(
            id=str(speaker.name),
            include_loopback=True
        )

        frames_bloque = int(SAMPLE_RATE * BLOQUE_SEGUNDOS)
        frames_silencio = int(SAMPLE_RATE * SILENCIO_FINAL)

        grabando_evento = False
        frames_evento = 0
        frames_silencio_actual = 0

        with loopback.recorder(
            samplerate=SAMPLE_RATE
        ) as recorder:

            while not _detener.is_set():

                audio = recorder.record(
                    numframes=frames_bloque
                )

                audio = np.asarray(audio)

                # Convertir estéreo a mono
                if audio.ndim > 1:
                    audio = np.mean(audio, axis=1)

                # Calcular volumen RMS
                rms = np.sqrt(
                    np.mean(np.square(audio))
                )

                if rms >= UMBRAL_RMS:

                    if not grabando_evento:
                        grabando_evento = True
                        frames_evento = 0
                        frames_silencio_actual = 0

                    frames_evento += len(audio)
                    frames_silencio_actual = 0

                elif grabando_evento:

                    # Contar el tiempo transcurrido del evento
                    frames_evento += len(audio)
                    frames_silencio_actual += len(audio)

                    # Finalizar cuando se alcanza el silencio
                    if frames_silencio_actual >= frames_silencio:

                        frames_sonido = (
                            frames_evento - frames_silencio_actual
                        )

                        duracion = frames_sonido / SAMPLE_RATE

                        # Filtrar por duración
                        if (
                            DURACION_MINIMA_AVION
                            <= duracion
                            <= DURACION_MAXIMA_AVION
                        ):
                            _eventos_avion.put(True)

                        # Reiniciar para el siguiente sonido
                        grabando_evento = False
                        frames_evento = 0
                        frames_silencio_actual = 0

    except Exception as error:
        print(f"Error en detector de avion: {error}")


# ==========================================
# FUNCIONES EXPORTABLES
# ==========================================

def iniciar_detector():

    global _thread_detector

    if (
        _thread_detector is not None
        and _thread_detector.is_alive()
    ):
        return

    _detener.clear()

    _thread_detector = threading.Thread(
        target=_escuchar_audio,
        daemon=True
    )

    _thread_detector.start()


def obtener_deteccion():

    """
    Devuelve:
        True  = Se detectó un avión.
        False = No hay detecciones pendientes.
    """

    try:
        return _eventos_avion.get_nowait()

    except queue.Empty:
        return False


def detener_detector():

    _detener.set()
