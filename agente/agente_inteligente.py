# ==========================================
# SMARTFACTORYBOT - AGENTE INTELIGENTE
# ==========================================

from chatbot.prediccion import predecir_intencion
from chatbot.chatbot import responder

from vision.prediccion_visual import predecir_equipo
from agente.reglas import evaluar_coherencia


def ejecutar_agente(texto="", ruta_imagen=None):

    texto = texto.strip() if isinstance(texto, str) else ""

    if not texto and not ruta_imagen:
        return {
            "estado": "ERROR",
            "mensaje": "Ingresa una consulta o selecciona una imagen."
        }

    intencion = None
    categoria = None

    # Procesamiento NLP
    if texto:
        intencion = predecir_intencion(texto)

    # Procesamiento visual
    if ruta_imagen:
        resultado_visual = predecir_equipo(ruta_imagen)
        categoria = resultado_visual["categoria"]

    # Evaluar coherencia
    coherencia = evaluar_coherencia(intencion, categoria)

    # Generar respuesta
    if intencion and intencion != "desconocida":
        respuesta = responder(intencion)

    elif categoria == "impresoras":
        respuesta = responder("impresoras")

    elif categoria == "scanners":
        respuesta = responder("scanners")

    elif categoria == "computadoras":
        respuesta = (
            "Se identificó una computadora. "
            "Verifica su alimentación, conexión y funcionamiento."
        )

    else:
        respuesta = responder("desconocida")

    if coherencia == "REVISAR":
        respuesta += (
            "\n\nLa imagen no coincide con el equipo "
            "mencionado en la consulta. Verifica la fotografía."
        )

    return {
        "estado": "OK",
        "intencion": intencion,
        "categoria_visual": categoria,
        "coherencia": coherencia,
        "respuesta": respuesta
    }


# ==========================================
# PRUEBA LOCAL
# ==========================================

if __name__ == "__main__":

    resultado = ejecutar_agente(
        texto="mi impresora no funciona"
    )

    print("\n=== RESULTADO DEL AGENTE ===")

    for clave, valor in resultado.items():
        print(f"{clave}: {valor}")