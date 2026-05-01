import numpy as np
from PIL import Image
import matplotlib.cm as cm


COLORMAPS_DISPONIVEIS = [
    "jet", "hsv", "hot", "cool", "rainbow",
    "plasma", "viridis", "inferno", "magma",
    "turbo", "RdYlGn", "Spectral",
]


def fatiamento_colormap(img: Image.Image, colormap: str = "jet") -> Image.Image:
    gray = np.array(img.convert("L"), dtype=np.float64) / 255.0
    cmap = cm.get_cmap(colormap)
    rgba = cmap(gray)                                  # shape (H, W, 4), float [0,1]
    rgb  = (rgba[:, :, :3] * 255).astype(np.uint8)
    return Image.fromarray(rgb, "RGB")

def fatiamento_intervalos(
    img: Image.Image,
    intervalos: list[tuple[int, int, tuple[int, int, int]]],
) -> Image.Image:
    gray = np.array(img.convert("L"), dtype=np.uint8)

    # começa com a imagem em cinza (R=G=B=gray)
    out = np.stack([gray, gray, gray], axis=-1).astype(np.uint8)

    for (lo, hi, color) in intervalos:
        mask = (gray >= lo) & (gray <= hi)
        out[mask] = color

    return Image.fromarray(out, "RGB")


def gerar_intervalos_uniformes(
    n: int,
    colormap: str = "jet",
) -> list[tuple[int, int, tuple[int, int, int]]]:
    cmap = cm.get_cmap(colormap, n)
    step = 256 // n
    result = []
    for i in range(n):
        lo = i * step
        hi = (i + 1) * step - 1 if i < n - 1 else 255
        rgba = cmap(i / max(n - 1, 1))
        r, g, b = int(rgba[0] * 255), int(rgba[1] * 255), int(rgba[2] * 255)
        result.append((lo, hi, (r, g, b)))
    return result