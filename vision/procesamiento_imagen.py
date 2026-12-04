from pathlib import Path

import cv2
import numpy as np
from skimage.feature import hog


TAMANO_IMAGEN = (128, 128)

EXTENSIONES = {".jpg", ".jpeg", ".png", ".webp"}


def procesar_imagen(ruta_imagen):
    """
    Carga una imagen y extrae características HOG.
    """

    ruta = Path(ruta_imagen)

    if not ruta.exists():
        raise FileNotFoundError(
            f"No se encontró la imagen: {ruta}"
        )

    imagen = cv2.imread(str(ruta))

    if imagen is None:
        raise ValueError(
            f"No se pudo leer la imagen: {ruta}"
        )

    # Convertir a escala de grises
    gris = cv2.cvtColor(
        imagen,
        cv2.COLOR_BGR2GRAY
    )

    # Normalizar tamaño
    gris = cv2.resize(
        gris,
        TAMANO_IMAGEN
    )

    # Extraer características HOG
    caracteristicas = hog(
        gris,
        orientations=9,
        pixels_per_cell=(8, 8),
        cells_per_block=(2, 2),
        block_norm="L2-Hys",
        feature_vector=True
    )

    return np.asarray(caracteristicas, dtype=np.float32)


def cargar_dataset(ruta_dataset="data/imagenes"):
    """
    Recorre las carpetas y prepara imágenes y etiquetas.
    """

    ruta_base = Path(ruta_dataset)

    caracteristicas = []
    etiquetas = []

    for categoria in [
        "computadoras",
        "impresoras",
        "scanners"
    ]:

        carpeta = ruta_base / categoria

        if not carpeta.exists():
            print(f"Carpeta no encontrada: {carpeta}")
            continue

        for archivo in carpeta.iterdir():

            if archivo.suffix.lower() not in EXTENSIONES:
                continue

            try:
                vector = procesar_imagen(archivo)

                caracteristicas.append(vector)
                etiquetas.append(categoria)

            except Exception as error:
                print(
                    f"Error procesando {archivo.name}: {error}"
                )

    return (
        np.asarray(caracteristicas, dtype=np.float32),
        np.asarray(etiquetas)
    )