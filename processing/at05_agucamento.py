import numpy as np
from PIL import Image
from scipy.ndimage import maximum_filter, minimum_filter, median_filter



def filtro_maximo(img: Image.Image, size: int) -> Image.Image:
    arr = np.array(img.convert("L"), dtype=np.uint8)
    out = maximum_filter(arr, size=size)
    return Image.fromarray(out).convert("RGB")


def filtro_minimo(img: Image.Image, size: int) -> Image.Image:
    arr = np.array(img.convert("L"), dtype=np.uint8)
    out = minimum_filter(arr, size=size)
    return Image.fromarray(out).convert("RGB")


def filtro_mediana(img: Image.Image, size: int) -> Image.Image:
    arr = np.array(img.convert("L"), dtype=np.uint8)
    out = median_filter(arr, size=size)
    return Image.fromarray(out).convert("RGB")

MASCARA_LAPLACIANA = np.array([
    [1,  1, 1],
    [1, -8, 1],
    [1,  1, 1],
], dtype=np.float64)


def aplicar_laplaciano(img: Image.Image) -> dict[str, Image.Image]:
    from scipy.ndimage import convolve

    gray = np.array(img.convert("L"), dtype=np.float64)

    # convolução com a máscara Laplaciana
    lap = convolve(gray, MASCARA_LAPLACIANA, mode="reflect")

    # (a) sem ajuste: clip direto em [0, 255]
    sem_ajuste = np.clip(lap, 0, 255).astype(np.uint8)

    # (b) com ajuste: normalização min-máx = [0, 255]
    lap_min, lap_max = lap.min(), lap.max()
    if lap_max > lap_min:
        com_ajuste = ((lap - lap_min) / (lap_max - lap_min) * 255).astype(np.uint8)
    else:
        com_ajuste = np.zeros_like(gray, dtype=np.uint8)

    # (c) aguçamento: f − f  (centro negativo = subtração aguça)
    agucado = np.clip(gray - lap, 0, 255).astype(np.uint8)

    return {
        "sem_ajuste": Image.fromarray(sem_ajuste).convert("RGB"),
        "com_ajuste": Image.fromarray(com_ajuste).convert("RGB"),
        "agucado":    Image.fromarray(agucado).convert("RGB"),
    }