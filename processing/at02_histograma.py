import numpy as np
from PIL import Image


def calcular_histograma(img: Image.Image) -> np.ndarray:
    gray = np.array(img.convert("L"), dtype=np.uint8)
    hist, _ = np.histogram(gray.flatten(), bins=256, range=(0, 256))
    return hist


def equalizar_histograma(img: Image.Image) -> tuple[Image.Image, np.ndarray, np.ndarray]:
    gray = np.array(img.convert("L"), dtype=np.uint8)

    # histograma original
    hist_in, _ = np.histogram(gray.flatten(), bins=256, range=(0, 256))

    # CDF normalizada → mapeamento de intensidade
    cdf = hist_in.cumsum()
    cdf_min = cdf[cdf > 0].min()           # ignora bins vazios
    n_pixels = gray.size
    L = 256

    lut = np.round((L - 1) * (cdf - cdf_min) / (n_pixels - cdf_min))
    lut = np.clip(lut, 0, 255).astype(np.uint8)

    # aplica o mapeamento
    gray_eq = lut[gray]

    # histograma da imagem equalizada
    hist_out, _ = np.histogram(gray_eq.flatten(), bins=256, range=(0, 256))

    img_eq = Image.fromarray(gray_eq).convert("RGB")
    return img_eq, hist_in, hist_out