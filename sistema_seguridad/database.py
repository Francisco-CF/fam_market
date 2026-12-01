import mysql.connector
from config import DB_CONFIG


def get_connection():
    return mysql.connector.connect(**DB_CONFIG)


def init_database():
    """Crea las tablas si no existen (idéntico al Sistema de Caja).

    NO crea la base de datos: si no existe, es casi seguro que este sistema está
    apuntando a OTRO servidor MySQL distinto al de la Caja (host/puerto mal puestos).
    Crear una base vacía en silencio era justo lo que ocultaba el problema.
    """
    try:
        conn = get_connection()
    except mysql.connector.Error as e:
        raise SystemExit(
            f"\n❌ No se pudo abrir la base '{DB_CONFIG['database']}' en "
            f"{DB_CONFIG['host']}:{DB_CONFIG['port']}\n   {e}\n"
            "   → Revisa que MySQL esté encendido y que host/puerto sean los MISMOS que en sistema_caja/config.py.\n"
            "   → Si la Caja nunca se ha ejecutado, ejecútala una vez para que cree la base."
        )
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
    """Datos para comprobar que Caja y Seguridad usan LA MISMA base de datos.
    Si 'server_id' / 'puerto' / 'productos' no coinciden con lo que ves en la Caja,
    los dos sistemas están conectados a servidores distintos."""
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute("SELECT @@port AS puerto, @@hostname AS equipo, @@server_id AS server_id, DATABASE() AS base")
        info = cur.fetchone()
        cur.execute("SELECT COUNT(*) AS n FROM producto")
        info["productos"] = cur.fetchone()["n"]
        cur.execute("SELECT COUNT(*) AS n FROM producto WHERE estado='vendido'")
        info["productos_vendidos"] = cur.fetchone()["n"]
        cur.execute("SELECT COUNT(*) AS n FROM venta WHERE estado='pagado'")
        info["ventas_pagadas"] = cur.fetchone()["n"]
        cur.execute("SELECT COUNT(*) AS n FROM detalle_venta")
        info["detalles"] = cur.fetchone()["n"]
        info["config_host"] = DB_CONFIG["host"]
        return info
    finally:
        cur.close()
        conn.close()


def verificar_producto(codigo_qr):
    """Comprueba si el producto ya fue pagado.

    Un producto cuenta como PAGADO si cumple CUALQUIERA de estas dos señales:
      · producto.estado = 'vendido'   (la Caja lo marca al cobrar)
      · aparece en detalle_venta de una venta 'pagado'
    Antes solo se miraba la segunda: si el producto se vendió con una versión anterior
    de la Caja (que solo marcaba 'vendido') o la venta quedó con otro estado, Seguridad
    lo seguía viendo como NO pagado aunque ya estuviera cobrado.

    Devuelve (estado, mensaje, producto):
      "success" → pagado, puede pasar
      "danger"  → registrado pero NO pagado (ALARMA)
      "warning" → el código no existe en el sistema
    """
    codigo_qr = (codigo_qr or "").strip()
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute("""
            SELECT p.id, p.nombre, p.precio, p.estado,
                   (SELECT COUNT(*) FROM detalle_venta d
                      JOIN venta v ON v.id = d.venta_id
                     WHERE d.producto_id = p.id AND v.estado = 'pagado') AS pagos
              FROM producto p
             WHERE p.codigo_qr = %s
        """, (codigo_qr,))
        row = cur.fetchone()
        if not row:
            return "warning", "Producto NO registrado en el sistema.", None
        prod = {"nombre": row["nombre"], "precio": float(row["precio"]),
                "estado_bd": row["estado"], "pagos": int(row["pagos"])}
        pagado = (row["estado"] or "").strip().lower() == "vendido" or row["pagos"] > 0
        if pagado:
            return "success", f"PAGADO: {row['nombre']} — Pase autorizado.", prod
        return "danger", f"ALERTA: {row['nombre']} NO HA SIDO PAGADO.", prod
    finally:
        cur.close()
        conn.close()
