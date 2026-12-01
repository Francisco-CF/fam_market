import threading
import time

import serial
from config import ARDUINO_PORT, ARDUINO_BAUDRATE

_arduino = None
_lock = threading.Lock()


def init_arduino():
    global _arduino
    try:
        _arduino = serial.Serial(ARDUINO_PORT, ARDUINO_BAUDRATE, timeout=1)
        time.sleep(2)  # el Arduino se reinicia al abrir el puerto
        print(f"[Arduino] Conectado en {ARDUINO_PORT}")
        return True
    except Exception as e:
        _arduino = None
        print(f"[Arduino] ⚠️ No conectado: {e}")
        return False


def conectado():
    return bool(_arduino and _arduino.is_open)


def _enviar(comando: str):
    with _lock:
        if conectado():
            try:
                _arduino.write(comando.encode())
                print(f"[Arduino] → '{comando}'")
                return True
            except Exception as e:
                print(f"[Arduino] Error al enviar: {e}")
        else:
            print("[Arduino] Sin conexión, comando ignorado.")
        return False


def activar_alarma():
    return _enviar("A")


def silenciar_alarma():
    return _enviar("N")
