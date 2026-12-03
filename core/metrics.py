import math
import os
import wave

import numpy as np
from PIL import Image

from core.binary_utils import text_to_binary


def _load_media(original_path, stego_path, media_type):
    media_type = media_type.strip().lower()

    if not os.path.exists(original_path):
        raise FileNotFoundError(f"Original file not found: {original_path}")

    if not os.path.exists(stego_path):
        raise FileNotFoundError(f"Stego file not found: {stego_path}")

    if media_type == "image":
        with Image.open(original_path) as img:
            original = np.array(img.convert("RGB"), dtype=np.float64)
        with Image.open(stego_path) as img:
            stego = np.array(img.convert("RGB"), dtype=np.float64)

    elif media_type == "audio":
        with wave.open(original_path, "rb") as wav:
            if wav.getsampwidth() != 2:
                raise ValueError("Only 16-bit PCM WAV is supported.")
            original = np.frombuffer(
                wav.readframes(wav.getnframes()), dtype=np.int16
            ).astype(np.float64)
            original_params = wav.getparams()

        with wave.open(stego_path, "rb") as wav:
            if wav.getsampwidth() != 2:
                raise ValueError("Only 16-bit PCM WAV is supported.")
            stego = np.frombuffer(
                wav.readframes(wav.getnframes()), dtype=np.int16
            ).astype(np.float64)
            stego_params = wav.getparams()

        if original_params != stego_params:
            raise ValueError("Original and stego WAV parameters must match.")

    else:
        raise ValueError("media_type must be 'image' or 'audio'.")

    if original.shape != stego.shape:
        raise ValueError("Original and stego files must have matching dimensions.")

    return original, stego


def calculate_mse(
    original_path: str, stego_path: str, media_type: str = "image"
) -> float:
    original, stego = _load_media(original_path, stego_path, media_type)
    mse = np.mean((original - stego) ** 2)
    return float(mse)


def calculate_psnr(
    original_path: str, stego_path: str, media_type: str = "image"
) -> float:
    media_type = media_type.strip().lower()
    mse = calculate_mse(original_path, stego_path, media_type)
    if mse == 0:
        return float("inf")

    if media_type == "image":
        max_value = 255.0
    elif media_type == "audio":
        max_value = 32767.0
    else:
        raise ValueError("Unsupported media type.")

    psnr = 10 * math.log10((max_value**2) / mse)
    return float(psnr)


def _calculate_max_capacity(cover_path, media_type):
    media_type = media_type.strip().lower()

    if media_type == "image":
        with Image.open(cover_path) as img:
            width, height = img.size
        available_bits = width * height * 3

    elif media_type == "audio":
        with wave.open(cover_path, "rb") as wav:
            if wav.getcomptype() != "NONE":
                raise ValueError("Only uncompressed PCM WAV is supported.")
            if wav.getsampwidth() != 2:
                raise ValueError("Only 16-bit PCM WAV is supported.")
            total_samples = wav.getnframes() * wav.getnchannels()
        available_bits = total_samples

    else:
        raise ValueError("media_type must be 'image' or 'audio'.")

    return available_bits // 8


def check_capacity(
    cover_path: str, message: str, media_type: str = "image"
) -> dict:
    if not os.path.exists(cover_path):
        raise FileNotFoundError(f"Cover file not found: {cover_path}")

    if not isinstance(message, str):
        raise TypeError("Message must be a string.")

    required_bytes = len(text_to_binary(message)) // 8 if message else 0
    max_bytes = _calculate_max_capacity(cover_path, media_type)
    file_size_bytes = os.path.getsize(cover_path)

    return {
        "max_bytes": int(max_bytes),
        "required_bytes": int(required_bytes),
        "fits": required_bytes <= max_bytes,
        "file_size_bytes": int(file_size_bytes),
    }