# ==========================================
# SMARTFACTORYBOT - INICIALIZACION FLASK
# ==========================================

from flask import Flask

from api.routes import api_bp


def crear_app():

    app = Flask(__name__)

    app.register_blueprint(
        api_bp,
        url_prefix="/api"
    )

    return app