# ==========================================
# SMARTFACTORYBOT - REGLAS DEL AGENTE
# ==========================================

EQUIPOS_POR_INTENCION = {
    "impresoras": "impresoras",
    "scanners": "scanners"
}


def evaluar_coherencia(intencion, categoria):
    """
    Comprueba si la intención NLP coincide
    con la categoría visual.
    """

    equipo_esperado = EQUIPOS_POR_INTENCION.get(intencion)

    if not equipo_esperado:
        return "NO_APLICA"

    if not categoria:
        return "SIN_IMAGEN"

    if equipo_esperado == categoria:
        return "COINCIDE"

    return "REVISAR"