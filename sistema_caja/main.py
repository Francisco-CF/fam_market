"""SISTEMA DE CAJA — registra productos, genera QR y cobra ventas.
Un celular (misma WiFi) se usa como escáner y llena el carrito de la caja."""
import threading
import time

from config import SERVER_HOST, SERVER_PORT, USE_HTTPS
from core.database import init_database, diagnostico
from core.red import obtener_ip_local
from mobile.server import run_server, https_disponible
from ui.main_window import MainWindow


def main():
    print("=" * 60)
    print("🛒  F.A.M MARKET · SISTEMA DE CAJA")
    print("=" * 60)

    print("🛠️  Inicializando base de datos...")
    init_database()
    d = diagnostico()
    print(f"    ✔ MySQL {d['config_host']}:{d['puerto']} · base '{d['base']}' · productos: {d['productos']} (vendidos: {d['productos_vendidos']})")

    https = USE_HTTPS and https_disponible()
    if USE_HTTPS and not https:
        print("⚠️  Falta 'cryptography' (pip install cryptography): el celular no podrá usar la cámara por HTTP.")

    threading.Thread(target=run_server, args=(SERVER_HOST, SERVER_PORT, https), daemon=True).start()
    time.sleep(1.2)

    url = f"{'https' if https else 'http'}://{obtener_ip_local()}:{SERVER_PORT}/"
    print(f"📱  Celular-escáner (misma WiFi): {url}")
    print("=" * 60)

    MainWindow(url).mainloop()


if __name__ == "__main__":
    main()
