import numpy as np
from PIL import Image
from scipy.ndimage import convolve


def gerar_kernel_gaussiano(size: int, sigma: float) -> np.ndarray:
    if size % 2 == 0:
        raise ValueError(f"O tamanho do kernel deve ser ímpar (recebido: {size}).")
    if sigma <= 0:
        raise ValueError(f"O desvio padrão deve ser positivo (recebido: {sigma}).")

    half = size // 2
    ax   = np.arange(-half, half + 1, dtype=np.float64)   # [-half ... 0 ... half]
    xx, yy = np.meshgrid(ax, ax)
    kernel   = np.exp(-(xx ** 2 + yy ** 2) / (2.0 * sigma ** 2))
    return kernel / kernel.sum()


def aplicar_filtro_gaussiano(
    img: Image.Image,
    size: int,
    sigma: float,
) -> tuple[Image.Image, np.ndarray]:
    kernel = gerar_kernel_gaussiano(size, sigma)

    arr = np.array(img.convert("RGB"), dtype=np.float64)
    out = np.zeros_like(arr)

    for ch in range(3):
        out[:, :, ch] = convolve(arr[:, :, ch], kernel, mode="reflect")

    out = np.clip(out, 0, 255).astype(np.uint8)
    return Image.fromarray(out, "RGB"), kernel