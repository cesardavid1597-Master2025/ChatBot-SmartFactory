# ==========================================
# SMARTFACTORYBOT - RUTAS API REST
# ==========================================

from flask import Blueprint, jsonify

api_bp = Blueprint("api", __name__)


# ==========================================
# HEALTH CHECK
# ==========================================

@api_bp.route("/health", methods=["GET"])
def health():

    return jsonify({
        "estado": "OK",
        "aplicacion": "SmartFactoryBot",
        "servicio": "API REST Flask",
        "version": "1.0.0"
    }), 200

# ==========================================
# CHATBOT NLP - API REST
# ==========================================

from flask import request

from chatbot.prediccion import predecir_intencion
from chatbot.chatbot import responder


@api_bp.route("/chatbot", methods=["POST"])
def chatbot_api():

    datos = request.get_json(silent=True)

    if not isinstance(datos, dict):
        return jsonify({
            "estado": "ERROR",
            "mensaje": "Se requiere un JSON válido."
        }), 400

    texto = datos.get("texto", "")

    if not isinstance(texto, str) or not texto.strip():
        return jsonify({
            "estado": "ERROR",
            "mensaje": "Debes proporcionar una consulta."
        }), 400

    try:
        intencion = predecir_intencion(texto)

        respuesta = responder(intencion)

        return jsonify({
            "estado": "OK",
            "texto": texto,
            "intencion": intencion,
            "respuesta": respuesta
        }), 200

    except Exception:
        from flask import current_app
        current_app.logger.exception("Error en inferencia NLP")
        return jsonify({
            "estado": "ERROR",
            "mensaje": "No se pudo procesar la consulta."
        }), 500


# ==========================================
# CLASIFICADOR VISUAL - API REST
# ==========================================

import tempfile
import os

from pathlib import Path
from flask import request, current_app

from vision.prediccion_visual import predecir_equipo


@api_bp.route("/vision", methods=["POST"])
def vision_api():

    if "imagen" not in request.files:
        return jsonify({
            "estado": "ERROR",
            "mensaje": "Debes enviar una imagen."
        }), 400

    archivo = request.files["imagen"]

    if not archivo.filename:
        return jsonify({
            "estado": "ERROR",
            "mensaje": "No se seleccionó una imagen."
        }), 400

    extension = Path(archivo.filename).suffix.lower()

    if extension not in {".jpg", ".jpeg", ".png", ".webp"}:
        return jsonify({
            "estado": "ERROR",
            "mensaje": "Formato de imagen no permitido."
        }), 400

    ruta_temporal = None

    try:
        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=extension
        ) as temporal:

            archivo.save(temporal)
            ruta_temporal = temporal.name

        resultado = predecir_equipo(ruta_temporal)

        return jsonify(resultado), 200

    except Exception:
        current_app.logger.exception(
            "Error en clasificación visual"
        )

        return jsonify({
            "estado": "ERROR",
            "mensaje": "No se pudo clasificar la imagen."
        }), 500

    finally:
        if ruta_temporal and os.path.exists(ruta_temporal):
            os.remove(ruta_temporal)

# ==========================================
# AGENTE INTELIGENTE MULTIMODAL - API REST
# ==========================================

from agente.agente_inteligente import ejecutar_agente


@api_bp.route("/agente", methods=["POST"])
def agente_api():

    ruta_temporal = None

    try:
        # Recibir texto desde JSON o formulario
        if request.is_json:
            datos = request.get_json(silent=True)

            if not isinstance(datos, dict):
                return jsonify({
                    "estado": "ERROR",
                    "mensaje": "Se requiere un JSON válido."
                }), 400

            texto = datos.get("texto", "")

        else:
            texto = request.form.get("texto", "")

        if not isinstance(texto, str):
            return jsonify({
                "estado": "ERROR",
                "mensaje": "El texto debe ser una cadena."
            }), 400

        # Recibir imagen opcional
        archivo = request.files.get("imagen")

        if archivo and archivo.filename:

            extension = Path(archivo.filename).suffix.lower()

            if extension not in {".jpg", ".jpeg", ".png", ".webp"}:
                return jsonify({
                    "estado": "ERROR",
                    "mensaje": "Formato de imagen no permitido."
                }), 400

            with tempfile.NamedTemporaryFile(
                delete=False,
                suffix=extension
            ) as temporal:

                archivo.save(temporal)
                ruta_temporal = temporal.name

        # Ejecutar agente inteligente
        resultado = ejecutar_agente(
            texto=texto,
            ruta_imagen=ruta_temporal
        )

        codigo = 200 if resultado.get("estado") == "OK" else 400

        return jsonify(resultado), codigo

    except Exception:

        current_app.logger.exception(
            "Error en agente inteligente"
        )

        return jsonify({
            "estado": "ERROR",
            "mensaje": "No se pudo ejecutar el agente."
        }), 500

    finally:

        if ruta_temporal and os.path.exists(ruta_temporal):
            os.remove(ruta_temporal)