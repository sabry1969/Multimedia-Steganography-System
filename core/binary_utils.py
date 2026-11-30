EOF_DELIMITER = "1111111111111110"


def text_to_binary(text: str) -> str:
    """Convert UTF-8 text into a binary string with an EOF delimiter."""
    if not text:
        raise ValueError("Secret message cannot be empty.")
    data_bytes = text.encode("utf-8")
    binary_data = "".join(format(byte, "08b") for byte in data_bytes)
    return binary_data + EOF_DELIMITER


def binary_to_text(binary_str: str) -> str:
    """Convert a binary string (up to EOF delimiter) back into UTF-8 text."""
    eof_index = binary_str.find(EOF_DELIMITER)
    if eof_index != -1:
        binary_str = binary_str[:eof_index]

    byte_chunks = [
        binary_str[i : i + 8]
        for i in range(0, len(binary_str), 8)
        if len(binary_str[i : i + 8]) == 8
    ]
    raw_bytes = bytes(int(chunk, 2) for chunk in byte_chunks)
    return raw_bytes.decode("utf-8", errors="replace")