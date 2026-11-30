from PIL import Image


def _text_to_bits(text: str) -> str:
    data = text.encode("utf-8") + b"\x00"
    return "".join(f"{byte:08b}" for byte in data)


def _bits_to_text(bits: str) -> str:
    chars = bytearray()
    for i in range(0, len(bits) - 7, 8):
        byte = int(bits[i : i + 8], 2)
        if byte == 0:
            break
        chars.append(byte)
    return chars.decode("utf-8", errors="ignore")


def hide_text(image_path: str, secret_text: str, output_path: str) -> str:
    img = Image.open(image_path).convert("RGB")
    pixels = list(img.getdata())
    bits = _text_to_bits(secret_text)

    max_bits = len(pixels) * 3
    if len(bits) > max_bits:
        raise ValueError("Secret text is too large for the image capacity.")

    new_pixels = []
    bit_idx = 0
    total_bits = len(bits)

    for r, g, b in pixels:
        channels = [r, g, b]
        for c in range(3):
            if bit_idx < total_bits:
                channels[c] = (channels[c] & ~1) | int(bits[bit_idx])
                bit_idx += 1
        new_pixels.append(tuple(channels))

    stego_img = Image.new(img.mode, img.size)
    stego_img.putdata(new_pixels)
    stego_img.save(output_path, format="PNG")
    return output_path


def extract_text(stego_image_path: str) -> str:
    img = Image.open(stego_image_path).convert("RGB")
    pixels = list(img.getdata())

    bits = []
    for r, g, b in pixels:
        for channel in (r, g, b):
            bits.append(str(channel & 1))

    return _bits_to_text("".join(bits))