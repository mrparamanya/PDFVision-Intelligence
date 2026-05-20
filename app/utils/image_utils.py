from typing import Tuple
import numpy as np


def pixmap_to_ndarray(pix) -> Tuple[np.ndarray, int, int]:
    mode = "RGB" if pix.alpha == 0 else "RGBA"
    img = np.frombuffer(pix.samples, dtype=np.uint8)
    img = img.reshape(pix.height, pix.width, pix.n)
    if mode == "RGBA":
        img = img[:, :, :3]
    return img, pix.width, pix.height
