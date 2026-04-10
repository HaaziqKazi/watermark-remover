from pathlib import Path

from watermark_remover.config import GENERATORS


def generate_mask(generator: str, output_path: Path) -> Path:
    """Create a binary mask with Gaussian-blurred edges for the watermark region."""
    import cv2
    import numpy as np

    gen_config = GENERATORS[generator]
    width, height = gen_config["resolution"]

    mask = np.zeros((height, width), dtype=np.uint8)

    for wm in gen_config["watermarks"]:
        bbox = wm["bbox"]
        x1 = bbox["left"]
        y1 = bbox["top"]
        x2 = x1 + bbox["width"]
        y2 = y1 + bbox["height"]

        mask[y1:y2, x1:x2] = 255

        blur_kernel = wm["blur_kernel"]
        blur_sigma = wm["blur_sigma"]

    # Apply Gaussian blur to the entire mask for feathered edges
    mask = cv2.GaussianBlur(mask, (blur_kernel, blur_kernel), blur_sigma)

    cv2.imwrite(str(output_path), mask)
    print(f"Generated mask at {output_path}")
    return output_path
