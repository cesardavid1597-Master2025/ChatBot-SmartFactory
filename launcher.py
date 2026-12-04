# ==========================================
# SMARTFACTORYBOT - LAUNCHER
# Compatible con PyInstaller
# ==========================================

import os
import sys
import time
import socket
import threading
import webbrowser

from pathlib import Path


# ==========================================
# CONFIGURACION
# ==========================================

FLASK_PORT = 5000
STREAMLIT_PORT = 8501


def obtener_directorio_base():

    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS)

    return Path(__file__).resolve().parent


BASE_DIR = obtener_directorio_base()

sys.path.insert(0, str(BASE_DIR))


# ==========================================
# VERIFICAR PUERTOS
# ==========================================

def puerto_disponible(puerto):

    with socket.socket(
        socket.AF_INET,
        socket.SOCK_STREAM
    ) as sock:

        return sock.connect_ex(
            ("127.0.0.1", puerto)
        ) != 0


# ==========================================
# INICIAR FLASK
# ==========================================

def iniciar_flask():

    from api import crear_app

    app = crear_app()

    print("Iniciando API Flask...")

    app.run(
        host="127.0.0.1",
        port=FLASK_PORT,
        debug=False,
        use_reloader=False
    )


# ==========================================
# ABRIR NAVEGADOR
# ==========================================

def abrir_navegador():

    url = f"http://127.0.0.1:{STREAMLIT_PORT}"

    for _ in range(60):

        if not puerto_disponible(STREAMLIT_PORT):

            time.sleep(2)

            print(f"Abriendo SmartFactoryBot: {url}")

            webbrowser.open(url)

            return

        time.sleep(1)

    print("No fue posible detectar Streamlit.")


# ==========================================
# INICIAR STREAMLIT
# ==========================================

def iniciar_streamlit():

    from streamlit.web import cli as stcli

    archivo = BASE_DIR / "web" / "app.py"

    if not archivo.exists():

        raise FileNotFoundError(
            f"No se encontro: {archivo}"
        )

    sys.argv = [
        "streamlit",
        "run",
        str(archivo),
        "--server.address=127.0.0.1",
        f"--server.port={STREAMLIT_PORT}",
        "--server.headless=true",
        "--browser.gatherUsageStats=false"
    ]

    print("Iniciando Streamlit...")

    stcli.main()


# ==========================================
# MAIN
# ==========================================

def main():

    print("=" * 45)
    print("SMARTFACTORYBOT")
    print("Iniciador de aplicacion")
    print("=" * 45)

    if not puerto_disponible(FLASK_PORT):

        print("El puerto 5000 ya esta ocupado.")
        return

    if not puerto_disponible(STREAMLIT_PORT):

        print("El puerto 8501 ya esta ocupado.")
        return

    # Flask en hilo independiente

    hilo_flask = threading.Thread(
        target=iniciar_flask,
        daemon=True
    )

    hilo_flask.start()

    # Esperar inicio de Flask

    for _ in range(30):

        if not puerto_disponible(FLASK_PORT):
            break

        time.sleep(1)

    else:

        print("No fue posible iniciar Flask.")
        return

    # Abrir navegador cuando Streamlit este listo

    hilo_navegador = threading.Thread(
        target=abrir_navegador,
        daemon=True
    )

    hilo_navegador.start()

    # Streamlit en hilo principal

    try:

        iniciar_streamlit()

    except KeyboardInterrupt:

        print("\nCerrando SmartFactoryBot...")

    except Exception as error:

        print(f"Error al iniciar Streamlit: {error}")
        raise


if __name__ == "__main__":

    main()