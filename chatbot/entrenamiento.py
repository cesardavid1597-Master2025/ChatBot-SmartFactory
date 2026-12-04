# ============================================================
# SMARTFACTORYBOT
# ENTRENAMIENTO DEL CLASIFICADOR DE INTENCIONES
# MODELO: SVM (LinearSVC)
# ============================================================

import pandas as pd
import joblib

from pathlib import Path
from datetime import datetime

import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix
)

from chatbot.preprocesamiento import preprocesar


# ============================================================
# 1. RUTAS DEL PROYECTO
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATASET = BASE_DIR / "data" / "dataset.csv"

CARPETA_MODELOS = BASE_DIR / "modelos"
CARPETA_EVIDENCIAS = BASE_DIR / "evidencias"

MODELO = CARPETA_MODELOS / "modelo_svm.pkl"

VECTORIZADOR = (
    CARPETA_MODELOS / "vectorizador_tfidf.pkl"
)

CARPETA_MODELOS.mkdir(parents=True, exist_ok=True)
CARPETA_EVIDENCIAS.mkdir(parents=True, exist_ok=True)


# ============================================================
# 2. CARGA Y VALIDACIÓN DEL DATASET
# ============================================================

print("\n======================================")
print("SMARTFACTORYBOT - ENTRENAMIENTO SVM")
print("======================================")

print("\nCargando dataset...")

if not DATASET.exists():
    raise FileNotFoundError(
        f"No se encontró el dataset: {DATASET}"
    )

df = pd.read_csv(DATASET)

columnas_requeridas = {"texto", "intencion"}

if not columnas_requeridas.issubset(df.columns):
    raise ValueError(
        "El dataset debe contener las columnas "
        "'texto' e 'intencion'."
    )

df = df.dropna(subset=["texto", "intencion"]).copy()

df["texto"] = df["texto"].astype(str)
df["intencion"] = df["intencion"].astype(str)

df = df[
    (df["texto"].str.strip() != "") &
    (df["intencion"].str.strip() != "")
].copy()

if df.empty:
    raise ValueError("El dataset no contiene registros válidos.")

print(f"\nRegistros disponibles: {len(df)}")

print("\nDistribución de intenciones:")
print(df["intencion"].value_counts())


# ============================================================
# 3. PREPROCESAMIENTO NLP
# ============================================================

print("\n======================================")
print("PREPROCESAMIENTO NLP")
print("======================================")

df["texto_procesado"] = df["texto"].apply(preprocesar)

df = df[
    df["texto_procesado"].str.strip() != ""
].copy()

print("\nEjemplos de preprocesamiento:")

for i in range(min(5, len(df))):

    print(f"\nOriginal: {df.iloc[i]['texto']}")

    print(
        f"Procesado: "
        f"{df.iloc[i]['texto_procesado']}"
    )


# ============================================================
# 4. VARIABLES DE ENTRENAMIENTO
# ============================================================

X = df["texto_procesado"]
y = df["intencion"]

if y.nunique() < 2:
    raise ValueError(
        "Se necesitan al menos dos intenciones diferentes."
    )

conteos = y.value_counts()

if conteos.min() < 2:
    raise ValueError(
        "Cada intención necesita al menos dos ejemplos "
        "para realizar una división estratificada."
    )


# ============================================================
# 5. DIVISIÓN ENTRENAMIENTO / PRUEBA
# ============================================================

print("\n======================================")
print("DIVISIÓN DEL DATASET")
print("======================================")

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print(f"\nRegistros entrenamiento: {len(X_train)}")
print(f"Registros prueba: {len(X_test)}")


# ============================================================
# 6. VECTORIZACIÓN TF-IDF
# ============================================================

print("\n======================================")
print("VECTORIZACIÓN TF-IDF")
print("======================================")

vectorizador = TfidfVectorizer(
    ngram_range=(1, 2),
    min_df=2
)

# IMPORTANTE:
# TF-IDF se ajusta únicamente con los datos de entrenamiento.

X_train_tfidf = vectorizador.fit_transform(X_train)

# Los datos de prueba utilizan el vectorizador ya entrenado.

X_test_tfidf = vectorizador.transform(X_test)

terminos = len(
    vectorizador.get_feature_names_out()
)

print(f"\nTérminos TF-IDF: {terminos}")


# ============================================================
# 7. ENTRENAMIENTO SVM
# ============================================================

print("\n======================================")
print("ENTRENANDO MODELO SVM")
print("======================================")

modelo = LinearSVC(
    random_state=42,
    max_iter=10000
)

modelo.fit(
    X_train_tfidf,
    y_train
)

print("\nModelo SVM entrenado correctamente.")


# ============================================================
# 8. PREDICCIONES
# ============================================================

predicciones = modelo.predict(
    X_test_tfidf
)


# ============================================================
# 9. MÉTRICAS DE EVALUACIÓN
# ============================================================

accuracy = accuracy_score(
    y_test,
    predicciones
)

precision = precision_score(
    y_test,
    predicciones,
    average="weighted",
    zero_division=0
)

recall = recall_score(
    y_test,
    predicciones,
    average="weighted",
    zero_division=0
)

f1 = f1_score(
    y_test,
    predicciones,
    average="weighted",
    zero_division=0
)

reporte = classification_report(
    y_test,
    predicciones,
    zero_division=0
)

print("\n======================================")
print("RESULTADOS DEL MODELO")
print("======================================")

print(f"\nAccuracy:  {accuracy:.2%}")
print(f"Precision: {precision:.2%}")
print(f"Recall:    {recall:.2%}")
print(f"F1-score:  {f1:.2%}")

print("\nReporte de clasificación:")
print(reporte)


# ============================================================
# 10. MATRIZ DE CONFUSIÓN
# ============================================================

etiquetas = sorted(y.unique())

matriz = confusion_matrix(
    y_test,
    predicciones,
    labels=etiquetas
)

matriz_df = pd.DataFrame(
    matriz,
    index=etiquetas,
    columns=etiquetas
)

print("\nMatriz de confusión:")
print(matriz_df)


# ============================================================
# 11. GENERACIÓN DE TIMESTAMP
# ============================================================

timestamp = datetime.now().strftime(
    "%Y%m%d_%H%M%S"
)

REPORTE_TXT = (
    CARPETA_EVIDENCIAS /
    f"reporte_svm_{timestamp}.txt"
)

REPORTE_EXCEL = (
    CARPETA_EVIDENCIAS /
    f"metricas_svm_{timestamp}.xlsx"
)

GRAFICA_PNG = (
    CARPETA_EVIDENCIAS /
    f"matriz_confusion_svm_{timestamp}.png"
)


# ============================================================
# 12. REPORTE TXT
# ============================================================

with open(
    REPORTE_TXT,
    "w",
    encoding="utf-8"
) as archivo:

    archivo.write(
        "SMARTFACTORYBOT - REPORTE DE ENTRENAMIENTO SVM\n"
    )

    archivo.write("=" * 60 + "\n\n")

    archivo.write(
        f"Fecha: {datetime.now()}\n\n"
    )

    archivo.write(
        f"Registros utilizados: {len(df)}\n"
    )

    archivo.write(
        f"Registros entrenamiento: {len(X_train)}\n"
    )

    archivo.write(
        f"Registros prueba: {len(X_test)}\n"
    )

    archivo.write(
        f"Términos TF-IDF: {terminos}\n\n"
    )

    archivo.write(
        "MÉTRICAS GENERALES\n"
    )

    archivo.write(
        f"Accuracy: {accuracy:.4f}\n"
    )

    archivo.write(
        f"Precision: {precision:.4f}\n"
    )

    archivo.write(
        f"Recall: {recall:.4f}\n"
    )

    archivo.write(
        f"F1-score: {f1:.4f}\n\n"
    )

    archivo.write(
        "DISTRIBUCIÓN DE INTENCIONES\n"
    )

    archivo.write(
        str(df["intencion"].value_counts())
    )

    archivo.write(
        "\n\nREPORTE DE CLASIFICACIÓN\n"
    )

    archivo.write(reporte)

    archivo.write(
        "\nMATRIZ DE CONFUSIÓN\n"
    )

    archivo.write(str(matriz_df))


# ============================================================
# 13. EXPORTACIÓN A EXCEL
# ============================================================

reporte_dict = classification_report(
    y_test,
    predicciones,
    output_dict=True,
    zero_division=0
)

metricas_df = pd.DataFrame(
    reporte_dict
).transpose()

resumen_df = pd.DataFrame([
    {
        "Fecha": datetime.now(),
        "Modelo": "LinearSVC",
        "Registros": len(df),
        "Entrenamiento": len(X_train),
        "Prueba": len(X_test),
        "Terminos_TFIDF": terminos,
        "Accuracy": accuracy,
        "Precision": precision,
        "Recall": recall,
        "F1_score": f1
    }
])

distribucion_df = (
    df["intencion"]
    .value_counts()
    .rename_axis("Intencion")
    .reset_index(name="Cantidad")
)

with pd.ExcelWriter(
    REPORTE_EXCEL,
    engine="openpyxl"
) as writer:

    resumen_df.to_excel(
        writer,
        sheet_name="Resumen",
        index=False
    )

    metricas_df.to_excel(
        writer,
        sheet_name="Metricas"
    )

    matriz_df.to_excel(
        writer,
        sheet_name="Matriz_Confusion"
    )

    distribucion_df.to_excel(
        writer,
        sheet_name="Distribucion",
        index=False
    )


# ============================================================
# 14. GRÁFICA DE MATRIZ DE CONFUSIÓN
# ============================================================

plt.figure(figsize=(12, 9))

sns.heatmap(
    matriz_df,
    annot=True,
    fmt="d",
    cmap="Blues",
    linewidths=0.5
)

plt.title(
    "SmartFactoryBot - Matriz de Confusión SVM\n"
    f"Accuracy = {accuracy:.2%}"
)

plt.xlabel("Intención predicha")
plt.ylabel("Intención real")

plt.xticks(rotation=45, ha="right")
plt.yticks(rotation=0)

plt.tight_layout()

plt.savefig(
    GRAFICA_PNG,
    dpi=300,
    bbox_inches="tight"
)

plt.close()


# ============================================================
# 15. GUARDAR MODELO Y VECTORIZADOR
# ============================================================

joblib.dump(
    modelo,
    MODELO
)

joblib.dump(
    vectorizador,
    VECTORIZADOR
)


# ============================================================
# 16. RESUMEN FINAL
# ============================================================

print("\n======================================")
print("ENTRENAMIENTO FINALIZADO")
print("======================================")

print("\nModelo guardado en:")
print(MODELO)

print("\nVectorizador guardado en:")
print(VECTORIZADOR)

print("\nReporte TXT:")
print(REPORTE_TXT)

print("\nReporte Excel:")
print(REPORTE_EXCEL)

print("\nMatriz de confusión:")
print(GRAFICA_PNG)

print("\n======================================")
print("RESUMEN DE MÉTRICAS")
print("======================================")

print(f"Accuracy:  {accuracy:.2%}")
print(f"Precision: {precision:.2%}")
print(f"Recall:    {recall:.2%}")
print(f"F1-score:  {f1:.2%}")

print("\nEntrenamiento SVM completado correctamente.")