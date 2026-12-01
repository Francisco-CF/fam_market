"""Carrito de compra en memoria, compartido entre la ventana de escritorio
y el servidor que usa el celular-escáner."""
import threading
from core import database


class Carrito:
    def __init__(self):
        self._items = []
        self._lock = threading.Lock()
        self.version = 0              # cambia con cada modificación (para refrescar la UI)
        self._ultima_venta = None

    def agregar(self, prod):
        with self._lock:
            if any(i["codigo"] == prod["codigo_qr"] for i in self._items):
                return False
            self._items.append({
                "codigo": prod["codigo_qr"],
                "nombre": prod["nombre"],
                "precio": float(prod["precio"]),
            })
            self._ultima_venta = None
            self.version += 1
            return True

    def quitar(self, codigo):
        with self._lock:
            antes = len(self._items)
            self._items = [i for i in self._items if i["codigo"] != codigo]
            if len(self._items) != antes:
                self.version += 1

    def vaciar(self):
        with self._lock:
            self._items = []
            self.version += 1

    def codigos(self):
        with self._lock:
            return [i["codigo"] for i in self._items]

    def completar(self, venta_id, total, cantidad):
        with self._lock:
            self._items = []
            self._ultima_venta = {"id": venta_id, "total": round(total, 2), "cantidad": cantidad}
            self.version += 1

    def snapshot(self):
        with self._lock:
            total = round(sum(i["precio"] for i in self._items), 2)
            return {
                "items": [dict(i) for i in self._items],
                "total": total,
                "cantidad": len(self._items),
                "version": self.version,
                "ultima_venta": self._ultima_venta,
            }


carrito = Carrito()


def agregar_por_codigo(codigo):
    """Busca el producto y lo agrega al carrito. Devuelve (estado, mensaje)."""
    codigo = (codigo or "").strip()
    if not codigo:
        return "warning", "Código vacío."
    prod = database.obtener_producto(codigo)
    if not prod:
        return "error", "Producto no registrado en el sistema."
    if prod["estado"] == "vendido":
        return "warning", f"'{prod['nombre']}' ya fue vendido."
    if not carrito.agregar(prod):
        return "warning", f"'{prod['nombre']}' ya está en el carrito."
    return "success", f"Agregado: {prod['nombre']} (S/ {prod['precio']:.2f})"


def cobrar():
    """Cobra todo el carrito como una sola venta. Devuelve (estado, mensaje)."""
    codigos = carrito.codigos()
    if not codigos:
        return "warning", "El carrito está vacío."
    ok, msg, venta_id, total = database.registrar_venta(codigos)
    if not ok:
        return "danger", msg
    carrito.completar(venta_id, total, len(codigos))
    return "success", f"Venta #{venta_id} registrada · Total S/ {total:.2f}"
