# ---------- Base de datos (compartida con el Sistema de Caja) ----------
# Si la Caja está en OTRA computadora, pon aquí la IP de esa PC en "host"
# y asegúrate de que el usuario de MySQL permita conexiones remotas.
DB_CONFIG = {
    "host": "127.0.0.1",   # usar IP, no "localhost" (evita que Windows use IPv6/otro servidor)
    "port": 3307,
    "user": "root",
    "password": "",
    "database": "plazavea_db",   # mismo nombre en AMBOS sistemas (se mantiene para no perder tus datos)
    "connection_timeout": 5,
    "autocommit": True,
}

# ---------- Arduino (alarma) ----------
ARDUINO_PORT = "COM3"          # En Linux/Mac: "/dev/ttyUSB0" o "/dev/ttyACM0"
ARDUINO_BAUDRATE = 9600

# ---------- Servidor para el celular del guardia ----------
SERVER_HOST = "0.0.0.0"
SERVER_PORT = 5001             # distinto al de la Caja (5000) para poder correr ambos en una PC

# La cámara del celular exige HTTPS. Con True se usa un certificado autofirmado
# (el celular avisará de "conexión no segura": acepta continuar).
USE_HTTPS = True
