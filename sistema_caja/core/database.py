from decimal import Decimal
import mysql.connector
from config import DB_CONFIG


def get_connection():
    return mysql.connector.connect(**DB_CONFIG)


def init_database():
    """Crea la base de datos y tablas si no existen (idéntico al Sistema de Seguridad)."""
    cfg = {k: v for k, v in DB_CONFIG.items() if k != "database"}
    conn = mysql.connector.connect(**cfg)
    cur = conn.cursor()
    cur.execute(f"CREATE DATABASE IF NOT EXISTS {DB_CONFIG['database']} CHARACTER SET utf8mb4")
    conn.commit()
    cur.close()
    conn.close()

    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS producto (
            id INT AUTO_INCREMENT PRIMARY KEY,
            codigo_qr VARCHAR(100) UNIQUE NOT NULL,
            nombre VARCHAR(100) NOT NULL,
            precio DECIMAL(10,2) NOT NULL,
            estado VARCHAR(20) DEFAULT 'disponible',
            fecha_registro DATETIME DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS venta (
            id INT AUTO_INCREMENT PRIMARY KEY,
            fecha DATETIME DEFAULT CURRENT_TIMESTAMP,
            total DECIMAL(10,2) NOT NULL DEFAULT 0,
            estado VARCHAR(20) DEFAULT 'pagado'
        ) ENGINE=InnoDB
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS detalle_venta (
            id INT AUTO_INCREMENT PRIMARY KEY,
            venta_id INT NOT NULL,
            producto_id INT NOT NULL,
            precio DECIMAL(10,2) NOT NULL,
            FOREIGN KEY (venta_id) REFERENCES venta(id),
            FOREIGN KEY (producto_id) REFERENCES producto(id)
        ) ENGINE=InnoDB
    """)
    conn.commit()
    cur.close()
    conn.close()


def diagnostico():
    """Mismos datos que /api/diagnostico de Seguridad: deben coincidir en ambos sistemas."""
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute("SELECT @@port AS puerto, DATABASE() AS base")
        info = cur.fetchone()
        cur.execute("SELECT COUNT(*) AS n FROM producto")
        info["productos"] = cur.fetchone()["n"]
        cur.execute("SELECT COUNT(*) AS n FROM producto WHERE estado='vendido'")
        info["productos_vendidos"] = cur.fetchone()["n"]
        info["config_host"] = DB_CONFIG["host"]
        return info
    finally:
        cur.close()
        conn.close()


def _limpiar(row):
    if row and row.get("precio") is not None:
        row["precio"] = float(row["precio"])
    return row


# ---------------- Productos ----------------
def registrar_producto(codigo_qr, nombre, precio):
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            "INSERT INTO producto (codigo_qr, nombre, precio) VALUES (%s, %s, %s)",
            (codigo_qr, nombre, precio),
        )
        conn.commit()
        return True, f"Producto '{nombre}' registrado correctamente."
    except mysql.connector.IntegrityError:
        return False, "Este código QR ya está registrado."
    finally:
        cur.close()
        conn.close()


def obtener_producto(codigo_qr):
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute("SELECT * FROM producto WHERE codigo_qr=%s", (codigo_qr,))
        return _limpiar(cur.fetchone())
    finally:
        cur.close()
        conn.close()


def listar_productos(limite=200):
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute("SELECT * FROM producto ORDER BY id DESC LIMIT %s", (limite,))
        return [_limpiar(r) for r in cur.fetchall()]
    finally:
        cur.close()
        conn.close()


# ---------------- Ventas ----------------
def registrar_venta(codigos):
    """Registra UNA venta con todos los productos del carrito (transacción).
    Devuelve (ok, mensaje, venta_id, total)."""
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    try:
        conn.start_transaction()
        productos = []
        total = Decimal("0")
        for codigo in codigos:
            cur.execute(
                "SELECT id, nombre, precio, estado FROM producto WHERE codigo_qr=%s FOR UPDATE",
                (codigo,),
            )
            p = cur.fetchone()
            if not p:
                raise ValueError(f"Producto no encontrado: {codigo}")
            if p["estado"] == "vendido":
                raise ValueError(f"'{p['nombre']}' ya fue vendido.")
            productos.append(p)
            total += p["precio"]

        cur.execute("INSERT INTO venta (total, estado) VALUES (%s, 'pagado')", (total,))
        venta_id = cur.lastrowid
        for p in productos:
            cur.execute(
                "INSERT INTO detalle_venta (venta_id, producto_id, precio) VALUES (%s, %s, %s)",
                (venta_id, p["id"], p["precio"]),
            )
            cur.execute("UPDATE producto SET estado='vendido' WHERE id=%s", (p["id"],))
        conn.commit()
        return True, "Venta registrada.", venta_id, float(total)
    except ValueError as e:
        conn.rollback()
        return False, str(e), None, 0.0
    except Exception as e:
        conn.rollback()
        return False, f"Error de base de datos: {e}", None, 0.0
    finally:
        cur.close()
        conn.close()
