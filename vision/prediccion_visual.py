from pathlib import Path

import joblib

from vision.procesamiento_imagen import procesar_imagen


RUTA_MODELO = Path("modelos/modelo_visual.pkl")


def predecir_equipo(ruta_imagen):

    if not RUTA_MODELO.exists():
        raise FileNotFoundError(
            "No existe el modelo visual entrenado."
        )

    modelo = joblib.load(RUTA_MODELO)

    caracteristicas = procesar_imagen(ruta_imagen)

    prediccion = modelo.predict(
        [caracteristicas]
    )

    return {
        "categoria": str(prediccion[0]),
        "modelo": "HOG + SVM",
        "estado": "OK"
    }


if __name__ == "__main__":

    ruta = input("Ruta de la imagen: ").strip().strip('"')

    resultado = predecir_equipo(ruta)

    print("\n=== RESULTADO ===")
    print("Categoría:", resultado["categoria"])
    print("Modelo:", resultado["modelo"])
    print("Estado:", resultado["estado"])
    