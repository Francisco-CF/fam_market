"""Servidor que permite usar un celular como escáner de la caja."""
import logging
from flask import Flask, render_template, request, jsonify
from core import carrito as cart

app = Flask(__name__, template_folder="templates", static_folder="static")
logging.getLogger("werkzeug").setLevel(logging.ERROR)


def https_disponible():
    try:
        import cryptography  # noqa: F401
        return True
    except ImportError:
        return False


def _respuesta(estado, mensaje):
    return jsonify({"status": estado, "message": mensaje,
                    "carrito": cart.carrito.snapshot()})


@app.route("/")
def escaner():
    return render_template("escaner.html")


@app.route("/api/carrito")
def api_carrito():
    return jsonify(cart.carrito.snapshot())


@app.route("/api/agregar", methods=["POST"])
def api_agregar():
    codigo = ((request.get_json(silent=True) or {}).get("codigo") or "").strip()
    try:
        estado, msg = cart.agregar_por_codigo(codigo)
    except Exception as e:
        estado, msg = "danger", f"Error de base de datos: {e}"
    return _respuesta(estado, msg)


@app.route("/api/quitar", methods=["POST"])
def api_quitar():
    codigo = ((request.get_json(silent=True) or {}).get("codigo") or "").strip()
    cart.carrito.quitar(codigo)
    return _respuesta("success", "Producto quitado.")


def run_server(host="0.0.0.0", port=5000, https=True):
    ssl_ctx = "adhoc" if (https and https_disponible()) else None
    app.run(host=host, port=port, debug=False, use_reloader=False, ssl_context=ssl_ctx)
