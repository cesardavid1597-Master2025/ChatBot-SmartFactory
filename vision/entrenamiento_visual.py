from pathlib import Path

import joblib
import numpy as np

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix
)

from vision.procesamiento_imagen import cargar_dataset


def entrenar_modelo_visual():

    print("\n=== ENTRENAMIENTO VISUAL HOG + SVM ===")

    # 1. Cargar imágenes y características HOG
    X, y = cargar_dataset()

    print(f"Total de imágenes: {len(y)}")
    print(f"Características por imagen: {X.shape[1]}")

    clases, cantidades = np.unique(y, return_counts=True)

    for clase, cantidad in zip(clases, cantidades):
        print(f"{clase}: {cantidad}")

    # 2. Dividir entrenamiento y prueba
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.25,
        random_state=42,
        stratify=y
    )

    # 3. Crear modelo
    modelo = Pipeline([
        ("escalador", StandardScaler()),
        ("clasificador", SVC(
            kernel="linear",
            class_weight="balanced"
        ))
    ])

    # 4. Entrenar
    modelo.fit(X_train, y_train)

    # 5. Predecir
    y_pred = modelo.predict(X_test)

    # 6. Evaluar
    print("\n=== RESULTADOS ===")

    print("Accuracy:", accuracy_score(y_test, y_pred))

    print("Precision:", precision_score(
        y_test, y_pred,
        average="weighted",
        zero_division=0
    ))

    print("Recall:", recall_score(
        y_test, y_pred,
        average="weighted",
        zero_division=0
    ))

    print("F1-score:", f1_score(
        y_test, y_pred,
        average="weighted",
        zero_division=0
    ))

    print("\nReporte de clasificación:")
    print(classification_report(
        y_test, y_pred,
        zero_division=0
    ))

    print("\nMatriz de confusión:")
    print(confusion_matrix(y_test, y_pred))

    # 7. Guardar modelo
    carpeta_modelos = Path("modelos")
    carpeta_modelos.mkdir(exist_ok=True)

    ruta_modelo = carpeta_modelos / "modelo_visual.pkl"

    joblib.dump(modelo, ruta_modelo)

    print(f"\nModelo guardado en: {ruta_modelo}")


if __name__ == "__main__":
    entrenar_modelo_visual()