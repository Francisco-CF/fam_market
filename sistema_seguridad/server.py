"""Servidor del Sistema de Seguridad (se usa desde el celular del guardia)."""
import logging
from flask import Flask, render_template, request, jsonify

import database
import arduino_service

app = Flask(__name__, template_folder="templates", static_folder="static")
logging.getLogger("werkzeug").setLevel(logging.ERROR)


def https_disponible():
    try:
        import cryptography  # noqa: F401
        return True
    except ImportError:
        return False


@app.route("/")
def verificar_page():
    return render_template("verificar.html")


@app.route("/api/verificar", methods=["POST"])
def api_verificar():
    codigo = ((request.get_json(silent=True) or {}).get("codigo") or "").strip()
    if not codigo:
        return jsonify({"status": "warning", "message": "Código vacío."})
    try:
        estado, msg, prod = database.verificar_producto(codigo)
    except Exception as e:
        return jsonify({"status": "warning", "message": f"Error de base de datos: {e}"}), 500

    alarma = False
    if estado == "danger":
        alarma = arduino_service.activar_alarma()

    return jsonify({
        "status": estado,
        "message": msg,
        "producto": prod,
        "alarma_activada": alarma,
        "arduino_conectado": arduino_service.conectado(),
    })


@app.route("/api/diagnostico")
def api_diagnostico():
    """Abre https://IP:5001/api/diagnostico y compáralo con lo que muestra la Caja."""
    try:
        return jsonify(database.diagnostico())
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/silenciar", methods=["POST"])
def api_silenciar():
    arduino_service.silenciar_alarma()
    return jsonify({"status": "success", "message": "Alarma silenciada."})


def run_server(host="0.0.0.0", port=5001, https=True):
    ssl_ctx = "adhoc" if (https and https_disponible()) else None
    app.run(host=host, port=port, debug=False, use_reloader=False, ssl_context=ssl_ctx)
