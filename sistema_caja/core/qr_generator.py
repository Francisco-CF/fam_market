import os
import random
import string
import subprocess
import sys
from datetime import datetime

import qrcode

QR_FOLDER = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "qrs")
os.makedirs(QR_FOLDER, exist_ok=True)


def generar_codigo_unico():
    fecha = datetime.now().strftime("%Y%m%d")
    sufijo = "".join(random.choices(string.ascii_uppercase + string.digits, k=4))
    return f"PROD-{fecha}-{sufijo}"


def generar_qr(contenido: str, nombre_archivo: str = None, color: str = "black") -> str:
    if nombre_archivo is None:
        nombre_archivo = f"{contenido}.png"
    ruta = os.path.join(QR_FOLDER, nombre_archivo)
    qr = qrcode.QRCode(version=1, error_correction=qrcode.constants.ERROR_CORRECT_H,
                       box_size=10, border=4)
    qr.add_data(contenido)
    qr.make(fit=True)
    qr.make_image(fill_color=color, back_color="white").save(ruta)
    return ruta


def generar_lote(cantidad: int = 10, color: str = "black"):
    """Genera varios QR de prueba. Devuelve [(codigo, ruta), ...]."""
    lote = []
    for _ in range(cantidad):
        codigo = generar_codigo_unico()
        lote.append((codigo, generar_qr(codigo, color=color)))
    return lote


def ruta_qr(codigo: str) -> str:
    return os.path.join(QR_FOLDER, f"{codigo}.png")


def abrir_archivo(ruta: str, imprimir: bool = False):
    """Abre o imprime un archivo con el programa del sistema."""
    if os.name == "nt":
        os.startfile(ruta, "print" if imprimir else "open")
    elif sys.platform == "darwin":
        subprocess.Popen(["lpr" if imprimir else "open", ruta])
    else:
        subprocess.Popen(["lpr" if imprimir else "xdg-open", ruta])
