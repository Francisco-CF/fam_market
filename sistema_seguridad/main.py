"""SISTEMA DE SEGURIDAD — el guardia escanea el QR de cada producto con el celular.
Si NO está pagado: alerta en pantalla + alarma con Arduino."""
from config import SERVER_HOST, SERVER_PORT, USE_HTTPS
import database
import arduino_service
from server import run_server, https_disponible
import socket


def obtener_ip_local():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


def main():
    print("=" * 60)
    print("🛡️  F.A.M MARKET · SISTEMA DE SEGURIDAD")
    print("=" * 60)

    print("🛠️  Conectando a la base de datos...")
    database.init_database()
    d = database.diagnostico()
    print(f"    ✔ Conectado a MySQL {d['config_host']}:{d['puerto']} · base '{d['base']}'")
    print(f"      productos: {d['productos']} (vendidos: {d['productos_vendidos']}) · ventas pagadas: {d['ventas_pagadas']}")
    if d["productos"] == 0:
        print("      ⚠️  La base está VACÍA: ¿la Caja usa otro host/puerto? Deben ser iguales en ambos config.py.")

    print("🔌 Conectando con Arduino...")
    arduino_service.init_arduino()

    https = USE_HTTPS and https_disponible()
    if USE_HTTPS and not https:
        print("⚠️  Falta 'cryptography' (pip install cryptography): sin HTTPS la cámara del celular no funcionará.")

    url = f"{'https' if https else 'http'}://{obtener_ip_local()}:{SERVER_PORT}/"
    print("\n" + "=" * 60)
    print("📱  ABRE EN EL CELULAR DEL GUARDIA (misma WiFi):")
    print(f"    👉  {url}")
    print("=" * 60)
    print("(Ctrl+C para cerrar)\n")

    run_server(SERVER_HOST, SERVER_PORT, https)


if __name__ == "__main__":
    main()
