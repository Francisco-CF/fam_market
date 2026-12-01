# ---------- Base de datos (compartida con el Sistema de Seguridad) ----------
DB_CONFIG = {
    "host": "127.0.0.1",   # usar IP, no "localhost" (evita que Windows use IPv6/otro servidor)
    "port": 3307,
    "user": "root",
    "password": "",
    "database": "plazavea_db",   # mismo nombre en AMBOS sistemas (se mantiene para no perder tus datos)
    "connection_timeout": 5,
    "autocommit": True,
}

# ---------- Servidor para el celular-escáner de caja ----------
SERVER_HOST = "0.0.0.0"
SERVER_PORT = 5000

# La cámara del celular solo funciona en páginas HTTPS (o localhost).
# Con True se usa un certificado autofirmado: el celular mostrará un aviso
# de "conexión no segura" que debes aceptar una sola vez.
USE_HTTPS = True
