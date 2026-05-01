import numpy as np
from PIL import Image


def transformacao_potencia(img: Image.Image, gamma: float, c: float = 1.0) -> Image.Image:
    gray = np.array(img.convert("L"), dtype=np.float64) / 255.0
    out  = np.clip(c * (gray ** gamma), 0.0, 1.0)
    result = Image.fromarray((out * 255).astype(np.uint8))
    return result.convert("RGB")


def alargamento_contraste(
    img: Image.Image,
    r1: int, s1: int,
    r2: int, s2: int,
) -> Image.Image:
    gray = np.array(img.convert("L"), dtype=np.float64)
    out  = np.zeros_like(gray)

    # segmento 1: [0, r1] → [0, s1]
    m1 = s1 / r1 if r1 > 0 else 0.0
    mask1 = gray <= r1
    out[mask1] = m1 * gray[mask1]

    # segmento 2: (r1, r2] → (s1, s2]
    if r2 > r1:
        m2 = (s2 - s1) / (r2 - r1)
        mask2 = (gray > r1) & (gray <= r2)
        out[mask2] = s1 + m2 * (gray[mask2] - r1)

    # segmento 3: (r2, 255] → (s2, 255]
    if r2 < 255:
        m3 = (255 - s2) / (255 - r2)
        mask3 = gray > r2
        out[mask3] = s2 + m3 * (gray[mask3] - r2)

    result = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
    return result.convert("RGB")


def fatiamento_plano_bits(img: Image.Image, plano: int) -> Image.Image:
    if not 0 <= plano <= 7:
        raise ValueError(f"Plano de bits deve estar entre 0 e 7 (recebido: {plano})")

    gray   = np.array(img.convert("L"), dtype=np.uint8)
    bit    = ((gray >> plano) & 1) * 255
    result = Image.fromarray(bit.astype(np.uint8))
    return result.convert("RGB")