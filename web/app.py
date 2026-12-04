# ==========================================
# SMARTFACTORYBOT - INTERFAZ STREAMLIT
# ==========================================

import sys
from pathlib import Path

import streamlit as st
import requests

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))
API_URL = "http://127.0.0.1:5000/api/agente"
# ==========================================
# CONFIGURACION API FLASK
# ==========================================

API_URL = "http://127.0.0.1:5000/api/agente"

from chatbot.prediccion import predecir_intencion
from chatbot.chatbot import responder
from vision.prediccion_visual import predecir_equipo



# ==========================================
# CONFIGURACION
# ==========================================

st.set_page_config(
    page_title="SmartFactoryBot",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 SmartFactoryBot")

st.caption(
    "Sistema inteligente de asistencia técnica industrial"
)


# ==========================================
# MENU
# ==========================================

seccion = st.sidebar.radio(
    "Módulos",
    [
        "Chatbot",
        "Clasificador visual",
        "Agente inteligente",
        "Resultados"
    ]
)


# ==========================================
# CHATBOT
# ==========================================

if seccion == "Chatbot":

    st.header("Asistente de soporte técnico")

    if "mensajes" not in st.session_state:

        st.session_state.mensajes = []

    for mensaje in st.session_state.mensajes:

        with st.chat_message(mensaje["rol"]):

            st.write(mensaje["contenido"])

    pregunta = st.chat_input(
        "Describe tu problema técnico..."
    )

    if pregunta:

        st.session_state.mensajes.append({
            "rol": "user",
            "contenido": pregunta
        })

        intencion = predecir_intencion(pregunta)

        respuesta = responder(intencion)

        st.session_state.mensajes.append({
            "rol": "assistant",
            "contenido": respuesta
        })

        st.rerun()


# ==========================================
# CLASIFICADOR VISUAL
# ==========================================

elif seccion == "Clasificador visual":

    import tempfile
    import os

    st.header("Clasificador de equipos industriales")

    st.write(
        "Carga una imagen para identificar si corresponde "
        "a una computadora, impresora o escáner."
    )

    archivo = st.file_uploader(
        "Selecciona una imagen",
        type=["jpg", "jpeg", "png", "webp"]
    )

    if archivo is not None:

        st.image(
            archivo,
            caption="Imagen seleccionada",
            use_container_width=True
        )

        if st.button("🔍 Clasificar imagen"):

            ruta_temporal = None

            try:

                extension = Path(archivo.name).suffix.lower()

                with tempfile.NamedTemporaryFile(
                    delete=False,
                    suffix=extension
                ) as temporal:

                    temporal.write(archivo.getbuffer())
                    ruta_temporal = temporal.name

                with st.spinner("Analizando imagen..."):

                    resultado = predecir_equipo(
                        ruta_temporal
                    )

                categoria = resultado["categoria"]

                st.success(
                    f"Equipo identificado: {categoria.upper()}"
                )

                st.write(
                    f"**Modelo utilizado:** {resultado['modelo']}"
                )

                st.write(
                    f"**Estado:** {resultado['estado']}"
                )

                if categoria == "computadoras":

                    st.info(
                        "El sistema identificó una computadora."
                    )

                elif categoria == "impresoras":

                    st.info(
                        "El sistema identificó una impresora."
                    )

                elif categoria == "scanners":

                    st.info(
                        "El sistema identificó un escáner."
                    )

            except Exception as error:

                st.error(
                    "No fue posible clasificar la imagen."
                )

                st.caption(
                    f"Detalle técnico: {error}"
                )

            finally:

                if (
                    ruta_temporal is not None
                    and os.path.exists(ruta_temporal)
                ):
                    os.remove(ruta_temporal)


# ==========================================
# AGENTE INTELIGENTE
# ==========================================

elif seccion == "Agente inteligente":

    import tempfile
    import os

    st.header("🤖 Agente inteligente de soporte")

    st.write(
        "Describe un problema técnico y, opcionalmente, "
        "adjunta una imagen del equipo."
    )

    texto = st.text_area(
        "Describe el problema:",
        placeholder="Ejemplo: Mi impresora no funciona"
    )

    archivo = st.file_uploader(
        "Adjunta una fotografía (opcional)",
        type=["jpg", "jpeg", "png", "webp"],
        key="imagen_agente"
    )

    if archivo is not None:
        st.image(
            archivo,
            caption="Imagen del equipo",
            use_container_width=True
        )

    if st.button("🔍 Analizar problema"):

        ruta_temporal = None

        try:
            if not texto.strip() and archivo is None:
                st.warning(
                    "Ingresa una consulta o selecciona una imagen."
                )

            else:
                if archivo is not None:

                    extension = Path(archivo.name).suffix.lower()

                    with tempfile.NamedTemporaryFile(
                        delete=False,
                        suffix=extension
                    ) as temporal:

                        temporal.write(archivo.getbuffer())
                        ruta_temporal = temporal.name

                with st.spinner("Analizando problema..."):

                    datos = {"texto": texto}

                    if archivo is not None:

                        archivos = {
                            "imagen": (
                                archivo.name,
                                archivo.getvalue(),
                                archivo.type or "application/octet-stream"
                            )
                        }

                        respuesta_api = requests.post(
                            API_URL,
                            data=datos,
                            files=archivos,
                            timeout=60
                        )

                    else:

                        respuesta_api = requests.post(
                            API_URL,
                            json=datos,
                            timeout=60
                        )

                    respuesta_api.raise_for_status()
                    resultado = respuesta_api.json()

                if resultado["estado"] == "OK":

                    st.success("Análisis completado")

                    col1, col2 = st.columns(2)

                    with col1:
                        st.write("**Intención detectada:**")
                        st.info(
                            resultado["intencion"] or "No aplica"
                        )

                    with col2:
                        st.write("**Equipo identificado:**")
                        st.info(
                            resultado["categoria_visual"] or "Sin imagen"
                        )

                    st.write("**Coherencia:**")

                    if resultado["coherencia"] == "COINCIDE":
                        st.success("Texto e imagen coinciden")

                    elif resultado["coherencia"] == "REVISAR":
                        st.warning(
                            "La imagen no coincide con el equipo "
                            "mencionado en la consulta."
                        )

                    else:
                        st.info(resultado["coherencia"])

                    st.subheader("Recomendación")

                    st.write(resultado["respuesta"])

                else:
                    st.warning(
                        resultado.get(
                            "mensaje",
                            "No se pudo completar el análisis."
                        )
                    )

        except Exception as error:
            st.error("Ocurrió un error durante el análisis.")
            st.caption(f"Detalle técnico: {error}")

        finally:
            if (
                ruta_temporal is not None
                and os.path.exists(ruta_temporal)
            ):
                os.remove(ruta_temporal)


# ==========================================
# RESULTADOS
# ==========================================

elif seccion == "Resultados":

    st.header("Resultados del modelo NLP")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Accuracy", "86.00 %")
    col2.metric("Precision", "87.96 %")
    col3.metric("Recall", "86.00 %")
    col4.metric("F1-score", "85.86 %")

    st.caption(
        "Resultados obtenidos durante el entrenamiento "
        "del clasificador SVM."
    )
