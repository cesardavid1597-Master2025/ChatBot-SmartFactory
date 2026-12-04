# ============================================================
# SMARTFACTORYBOT
# PREDICCIÓN DE INTENCIONES CON SVM
# ============================================================

import joblib
import numpy as np

from pathlib import Path

from chatbot.preprocesamiento import preprocesar


# ============================================================
# 1. RUTAS DEL PROYECTO
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

MODELO_PATH = (
    BASE_DIR / "modelos" / "modelo_svm.pkl"
)

VECTORIZADOR_PATH = (
    BASE_DIR / "modelos" / "vectorizador_tfidf.pkl"
)


# ============================================================
# 2. CONFIGURACIÓN
# ============================================================

# Umbral provisional de similitud.
# Se deberá ajustar utilizando consultas conocidas y desconocidas.

UMBRAL_SIMILITUD = 0.15

INTENCION_DESCONOCIDA = "desconocida"


# ============================================================
# 3. CARGAR MODELO Y VECTORIZADOR
# ============================================================

if not MODELO_PATH.exists():
    raise FileNotFoundError(
        f"No se encontró el modelo SVM: {MODELO_PATH}"
    )

if not VECTORIZADOR_PATH.exists():
    raise FileNotFoundError(
        f"No se encontró el vectorizador: {VECTORIZADOR_PATH}"
    )

modelo = joblib.load(MODELO_PATH)

vectorizador = joblib.load(VECTORIZADOR_PATH)


# ============================================================
# 4. PREDICCIÓN DE INTENCIONES
# ============================================================

def predecir_intencion(texto):
    """
    Recibe una consulta y devuelve la intención detectada.

    Si el texto está vacío o no tiene suficiente
    coincidencia con el vocabulario del modelo,
    devuelve 'desconocida'.

    Compatible con main.py.
    """

    if not isinstance(texto, str):
        return INTENCION_DESCONOCIDA

    texto = texto.strip()

    if not texto:
        return INTENCION_DESCONOCIDA

    # ----------------------------------------
    # Preprocesamiento NLP
    # ----------------------------------------

    texto_procesado = preprocesar(texto)

    if not texto_procesado:
        return INTENCION_DESCONOCIDA

    # ----------------------------------------
    # Vectorización TF-IDF
    # ----------------------------------------

    vector = vectorizador.transform(
        [texto_procesado]
    )

    # ----------------------------------------
    # Validar vocabulario conocido
    # ----------------------------------------

    if vector.nnz == 0:
        return INTENCION_DESCONOCIDA

    # ----------------------------------------
    # Evaluar similitud con vocabulario
    # ----------------------------------------

    # Norma del vector TF-IDF.
    # Se utiliza para detectar vectores sin información.

    magnitud = np.sqrt(
        vector.multiply(vector).sum()
    )

    if magnitud == 0:
        return INTENCION_DESCONOCIDA

    # ----------------------------------------
    # Predicción SVM
    # ----------------------------------------

    intencion = modelo.predict(vector)[0]

    # ----------------------------------------
    # Evaluar puntuación del clasificador
    # ----------------------------------------

    puntuaciones = modelo.decision_function(vector)

    puntuacion_maxima = float(
        np.max(puntuaciones)
    )

    # IMPORTANTE:
    # decision_function NO devuelve probabilidades.
    # El umbral es experimental y debe calibrarse.

    if puntuacion_maxima < UMBRAL_SIMILITUD:
        return INTENCION_DESCONOCIDA

    return str(intencion)


# ============================================================
# 5. PRUEBAS
# ============================================================

if __name__ == "__main__":

    pruebas = [
        "hola",
        "no puedo entrar a itac",
        "la zebra no imprime etiquetas",
        "error en mes",
        "scanner no funciona",
        "como levantar un andon",
        "gracias por tu ayuda",
        "hasta luego",

        # Consultas desconocidas
        "cual es la capital de francia",
        "quien gano el mundial",
        "quiero comprar una pizza",
        "cuanto cuesta un boleto de avion",

        # Casos especiales
        "",
        "123456789",
        "xyzabc"
    ]

    print("\n======================================")
    print("SMARTFACTORYBOT - PRUEBAS SVM")
    print("======================================")

    for texto in pruebas:

        prediccion = predecir_intencion(texto)

        print(f"\nConsulta: {texto!r}")
        print(f"Intención: {prediccion}")

    print("\n======================================")
    print("PRUEBAS FINALIZADAS")
    print("======================================")