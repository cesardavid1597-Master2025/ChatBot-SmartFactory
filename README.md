# SmartFactoryBot

**Sistema inteligente de asistencia técnica industrial con procesamiento de lenguaje natural y visión artificial**

**Autor:** César Díaz  
**Contexto:** Proyecto académico de la materia *Desarrollo de aplicaciones con inteligencia artificial*, Tecmilenio (Bimestre 2).  
**Estado:** Prototipo funcional en entorno local.  
**Fecha de documentación:** 3 de diciembre de 2026.

## 1. Descripción

SmartFactoryBot es un prototipo de asistencia técnica que combina clasificación de consultas en lenguaje natural, clasificación de imágenes y un agente multimodal para apoyar la identificación de equipos y orientar respuestas a problemas técnicos. La interfaz está desarrollada con Streamlit y el servicio REST con Flask.

El sistema trabaja actualmente **en una computadora local**. No se ha desplegado en la nube ni se ha generado un ejecutable de Windows.

## 2. Objetivos

**Objetivo general:** Desarrollar y evaluar una aplicación modular de inteligencia artificial que interprete consultas técnicas e imágenes de equipos y presente recomendaciones de soporte.

**Objetivos específicos:**

- Clasificar la intención de consultas escritas mediante TF-IDF y una máquina de vectores de soporte (SVM).
- Clasificar imágenes de computadoras, impresoras y escáneres mediante características HOG y SVM.
- Combinar resultados textuales y visuales mediante reglas de coherencia.
- Exponer funcionalidades mediante una API REST Flask y una interfaz Streamlit.
- Registrar resultados de evaluación y pruebas para la entrega académica.

## 3. Funcionalidades

| Módulo en Streamlit | Descripción | Integración |
| --- | --- | --- |
| Chatbot | Recibe preguntas, predice una intención y muestra una respuesta. | Llamadas directas a `chatbot.prediccion` y `chatbot.chatbot`. |
| Clasificador visual | Permite cargar una imagen e identifica una categoría de equipo. | Llamada directa a `vision.prediccion_visual`. |
| Agente inteligente | Recibe texto y una imagen opcional, analiza ambos y devuelve una recomendación. | Solicitud HTTP POST a Flask. |
| Resultados | Muestra las métricas registradas del modelo NLP. | Valores de evaluación presentados en la interfaz. |

El agente puede devolver estados de coherencia como `COINCIDE`, `REVISAR` y `SIN_IMAGEN`, dependiendo de los datos proporcionados y las reglas implementadas.

## 4. Tecnologías

- **Lenguaje:** Python 3.13 (entorno local validado).
- **Interfaz:** Streamlit 1.67.0.
- **API REST:** Flask 3.1.3 y Requests 2.34.2.
- **Aprendizaje automático:** scikit-learn 1.9.0.
- **NLP:** NLTK 3.10.3 y vectorización TF-IDF.
- **Visión artificial:** OpenCV 5.1.0.95, scikit-image 0.26.0 y Pillow 13.0.0.
- **Datos y cálculo:** pandas 3.1.2 y NumPy 2.5.2.
- **Persistencia de modelos:** archivos serializados `.pkl`.

Las versiones anteriores corresponden al entorno registrado en `requirements.txt`. Dicho archivo fue generado con `pip freeze` y contiene también dependencias transitivas.

## 5. Arquitectura y estructura

```text
ChatBotSmartFactory/
├── agente/
│   ├── agente_inteligente.py
│   └── reglas.py
├── api/
│   ├── __init__.py
│   └── routes.py
├── chatbot/
│   ├── chatbot.py
│   ├── entrenamiento.py
│   ├── prediccion.py
│   └── preprocesamiento.py
├── data/
│   ├── dataset.csv
│   ├── conversaciones.csv
│   └── imagenes/
│       ├── computadoras/
│       ├── impresoras/
│       └── scanners/
├── evidencias/
├── modelos/
│   ├── modelo_nb.pkl
│   ├── modelo_svm.pkl
│   ├── modelo_visual.pkl
│   └── vectorizador_tfidf.pkl
├── pruebas/
│   ├── test_api.py
│   ├── test_chatbot.py
│   └── test_vision.py
├── vision/
│   ├── entrenamiento_visual.py
│   ├── prediccion_visual.py
│   └── procesamiento_imagen.py
├── web/
│   └── app.py
├── main.py
├── run_api.py
├── requirements.txt
└── README.md
```

Se muestran los archivos principales; se omiten utilidades auxiliares y archivos de imágenes individuales. `api/__init__.py` implementa una fábrica de aplicación (`crear_app`) y registra el Blueprint con prefijo `/api`.

**Flujo funcional:**

1. El usuario interactúa con Streamlit.
2. Los módulos Chatbot y Clasificador visual invocan directamente los modelos locales.
3. El módulo Agente inteligente envía texto y, opcionalmente, una imagen a `POST /api/agente`.
4. Flask delega el análisis al agente, que integra los resultados de NLP y visión.
5. Streamlit presenta la intención, la categoría visual, la coherencia y la recomendación.

## 6. Instalación local

### Requisitos previos

- Windows con Python 3.13 y `pip` disponibles.
- Archivos del proyecto, incluidos los modelos entrenados.
- Permisos para crear y activar un entorno virtual.

Desde PowerShell, ubicarse en la carpeta raíz del proyecto:

```powershell
cd "RUTA_LOCAL\ChatBotSmartFactory"
```

Crear un entorno virtual nuevo si todavía no existe:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

> **Nota sobre el entorno validado:** Durante el desarrollo se utilizó `C:\SmartFactoryBotVenv`, fuera de OneDrive, para evitar problemas con rutas largas. Para reutilizar ese entorno en la computadora de desarrollo:
>
> ```powershell
> C:\SmartFactoryBotVenv\Scripts\Activate.ps1
> ```

Verificar las dependencias:

```powershell
python -m pip check
python -m streamlit --version
```

Si el preprocesamiento requiere recursos NLTK que no estén instalados, deben incorporarse al entorno antes de ejecutar el sistema. No se garantiza que `pip install` descargue automáticamente esos recursos.

### Ejecutar la API Flask

En la **primera terminal**, desde la raíz del proyecto y con el entorno activado:

```powershell
python run_api.py
```

Dirección local observada en las pruebas: `http://127.0.0.1:5000`.

Comprobar el estado del servicio en otra terminal:

```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:5000/api/health" -Method Get
```

### Ejecutar Streamlit

En una **segunda terminal**, con el mismo entorno activado y desde la raíz:

```powershell
python -m streamlit run web/app.py
```

Abrir la dirección local indicada por Streamlit, normalmente `http://localhost:8501`.

**Importante:** Mantener Flask en ejecución para usar el módulo Agente inteligente. El código de `web/app.py` tiene configurada la URL local `http://127.0.0.1:5000/api/agente`.

## 7. API REST

**Base local:** `http://127.0.0.1:5000/api`

| Método | Ruta | Entrada | Resultado |
| --- | --- | --- | --- |
| GET | `/health` | Ninguna | Estado, aplicación, servicio y versión de la API. |
| POST | `/chatbot` | JSON con `texto` | Intención y respuesta del chatbot. |
| POST | `/vision` | Formulario multipart con archivo `imagen` | Resultado del clasificador visual. |
| POST | `/agente` | JSON con `texto` o formulario con `texto` e `imagen` opcional | Resultado del agente multimodal. |

### Ejemplo: chatbot

```powershell
$body = @{ texto = "Mi impresora no funciona" } | ConvertTo-Json
Invoke-RestMethod -Uri "http://127.0.0.1:5000/api/chatbot" -Method Post -ContentType "application/json" -Body $body
```

Una respuesta exitosa del chatbot incluye `estado`, `texto`, `intencion` y `respuesta`.

### Ejemplo: agente con solo texto

```powershell
$body = @{ texto = "Mi impresora no funciona" } | ConvertTo-Json
Invoke-RestMethod -Uri "http://127.0.0.1:5000/api/agente" -Method Post -ContentType "application/json" -Body $body
```

El módulo Streamlit consulta campos como `estado`, `intencion`, `categoria_visual`, `coherencia` y `respuesta`.

Para enviar imágenes, usar `multipart/form-data` con el campo `imagen`; en el agente también puede incluirse el campo `texto`. Se admiten extensiones `.jpg`, `.jpeg`, `.png` y `.webp`. La API devuelve errores HTTP 400 para solicitudes inválidas y 500 para errores internos de procesamiento.

## 8. Modelos y entrenamiento

### Clasificador de texto

El sistema emplea representación **TF-IDF** y un clasificador **SVM** para identificar intenciones de consultas técnicas. En las pruebas documentadas se trabajó con 249 registros útiles, distribuidos en 199 para entrenamiento y 50 para prueba.

Los artefactos relevantes son:

- `modelos/modelo_svm.pkl`
- `modelos/vectorizador_tfidf.pkl`
- `chatbot/entrenamiento.py`
- `chatbot/prediccion.py`

También existe `modelo_nb.pkl` como artefacto adicional; su presencia no implica que sea el modelo utilizado por la interfaz actual.

### Clasificador visual

El modelo visual emplea características **HOG** y clasificación **SVM** para reconocer tres clases: computadoras, impresoras y escáneres. Se procesaron 58 imágenes y se generaron vectores de 8,100 características. El modelo serializado se encuentra en `modelos/modelo_visual.pkl`.

## 9. Resultados de evaluación

### NLP (SVM)

| Métrica | Resultado registrado |
| --- | ---: |
| Accuracy | 86.00 % |
| Precision ponderada | 87.96 % |
| Recall | 86.00 % |
| F1-score | 85.86 % |

### Visión artificial

| Métrica | Resultado registrado |
| --- | ---: |
| Accuracy inicial | 73.33 % |

Estos resultados corresponden a las evaluaciones del proyecto, no a una garantía de desempeño en producción. El conjunto visual es reducido y las métricas pueden variar al incorporar nuevas imágenes o condiciones de captura.

Los reportes, matrices de confusión y hojas de métricas se conservan en `evidencias/`.

## 10. Pruebas realizadas

Se validó localmente lo siguiente:

- Activación del entorno `SmartFactoryBotVenv` y ejecución de Streamlit 1.67.0.
- Inicio de Flask en `127.0.0.1:5000`.
- Apertura de la interfaz Streamlit.
- Consultas de texto y clasificación de imágenes.
- Integración multimodal Flask + Streamlit, con resultados de coherencia como `COINCIDE`, `REVISAR` y `SIN_IMAGEN`.
- Respuestas HTTP exitosas en pruebas previas de integración.

La carpeta `pruebas/` contiene `test_api.py`, `test_chatbot.py` y `test_vision.py`. La existencia de esos archivos no significa que se haya ejecutado recientemente una batería automatizada completa.

## 11. Limitaciones conocidas

- El sistema funciona en local; **no existe URL pública de despliegue**.
- No se ha generado ni validado un instalador o ejecutable Windows.
- El clasificador NLP puede asignar intenciones incorrectas a consultas fuera del dominio de entrenamiento. La detección de consultas desconocidas requiere mejoras.
- El clasificador visual fue entrenado con un conjunto pequeño de imágenes.
- El endpoint de carga de imágenes valida extensiones, pero no implementa todavía verificación robusta de contenido ni límite explícito de tamaño.
- `requirements.txt` es una captura completa del entorno y todavía no está depurado a dependencias directas.
- La reproducibilidad completa del entrenamiento requiere verificar recursos NLTK, particiones de datos y procedencia de imágenes.
- No se ha confirmado la licencia o procedencia de todas las imágenes del conjunto de datos; revisarlo antes de publicar el repositorio.

## 12. Trabajo futuro

1. Mejorar la detección de consultas fuera del dominio y reducir errores de intención.
2. Revisar el procedimiento de vectorización para evitar fuga de datos entre entrenamiento y prueba.
3. Ampliar y equilibrar el conjunto de imágenes.
4. Incorporar validación de archivos y límites de tamaño en la API.
5. Depurar dependencias y automatizar pruebas de instalación limpia.
6. Documentar fuentes y licencias de datos e imágenes.
7. Evaluar despliegue en la nube y creación de un ejecutable en una fase posterior.

## 13. Evidencias y entregables académicos

El proyecto dispone de reportes de clasificación, matrices de confusión, métricas en hojas de cálculo y capturas de la interfaz. Para la entrega académica quedan por consolidar el reporte final de 15 a 20 cuartillas, el video demostrativo de 5 a 10 minutos y el repositorio GitHub. La URL pública está pendiente por decisión de mantener el prototipo local.

## 14. Uso responsable

SmartFactoryBot es un **prototipo académico** de apoyo a consultas técnicas. Sus respuestas y predicciones pueden ser incorrectas; no deben sustituir procedimientos de seguridad, manuales oficiales ni la revisión de personal calificado. Antes de compartir el código, revisar datos sensibles, derechos de uso de imágenes y archivos de entrenamiento.

---

**SmartFactoryBot | Documentación inicial de la versión local funcional | Diciembre de 2026**
