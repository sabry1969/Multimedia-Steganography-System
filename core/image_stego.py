import math
import numpy as np
from PIL import Image

from core.binary_utils import EOF_DELIMITER, binary_to_text, text_to_binary


def encode_image(image_path: str, secret_text: str, output_path: str) -> dict:
    img = Image.open(image_path).convert("RGB")
    arr = np.array(img, dtype=np.uint8)
    flat = arr.reshape(-1)

    bits = text_to_binary(secret_text + EOF_DELIMITER)
    num_bits = len(bits)
    max_bits = len(flat)

    if num_bits > max_bits:
        raise ValueError(
            f"Message is too large for this image ({num_bits} > {max_bits})."
        )

    bit_arr = np.fromiter((1 if b == "1" else 0 for b in bits), dtype=np.uint8, count=num_bits)

    sample_before = flat[:5].tolist()

    modified_flat = flat.copy()
    modified_flat[:num_bits] = (modified_flat[:num_bits] & np.uint8(0xFE)) | bit_arr

    sample_after = modified_flat[:5].tolist()

    stego_arr = modified_flat.reshape(arr.shape)
    stego_img = Image.fromarray(stego_arr, mode="RGB")
    stego_img.save(output_path, format="PNG")

    pixels_modified = int(math.ceil(num_bits / 3))

    return {
        "status": "success",
        "output_path": output_path,
        "text_bits": bits,
        "pixels_modified": pixels_modified,
        "sample_before": sample_before,
        "sample_after": sample_after,
    }


def decode_image(stego_image_path: str) -> str:
    img = Image.open(stego_image_path).convert("RGB")
    arr = np.array(img, dtype=np.uint8)
    flat = arr.reshape(-1)

    lsb_bits = flat & np.uint8(1)
    bits_str = "".join("1" if val else "0" for val in lsb_bits)

    decoded_text = binary_to_text(bits_str)
    if EOF_DELIMITER in decoded_text:
        return decoded_text.split(EOF_DELIMITER, 1)[0]
    return decoded_text