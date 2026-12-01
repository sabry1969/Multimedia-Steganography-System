import wave
import numpy as np
from core.binary_utils import EOF_DELIMITER, binary_to_text, text_to_binary


def encode_audio(audio_path: str, secret_text: str, output_path: str) -> dict:
    """Hide secret_text inside a 16-bit PCM WAV file using LSB steganography."""
    bits = text_to_binary(secret_text)

    with wave.open(audio_path, "rb") as wav_in:
        params = wav_in.getparams()
        if params.sampwidth != 2:
            raise ValueError("Only 16-bit PCM WAV audio files are supported.")
        frames = wav_in.readframes(params.nframes)

    samples = np.frombuffer(frames, dtype=np.int16).copy()

    if len(bits) > len(samples):
        raise ValueError("Message is too large for this audio file")

    sample_before = samples[:5].tolist()

    bits_array = np.fromiter((int(b) for b in bits), dtype=np.int16, count=len(bits))
    samples[: len(bits)] = (samples[: len(bits)] & np.int16(-2)) | bits_array

    sample_after = samples[:5].tolist()

    with wave.open(output_path, "wb") as wav_out:
        wav_out.setparams(params)
        wav_out.writeframes(samples.tobytes())

    return {
        "status": "success",
        "output_path": output_path,
        "text_bits": bits,
        "samples_modified": len(bits),
        "sample_before": sample_before,
        "sample_after": sample_after,
    }


def decode_audio(audio_path: str) -> str:
    """Extract hidden UTF-8 text from a 16-bit PCM WAV file."""
    with wave.open(audio_path, "rb") as wav_in:
        if wav_in.getsampwidth() != 2:
            raise ValueError("Only 16-bit PCM WAV audio files are supported.")
        frames = wav_in.readframes(wav_in.getnframes())

    samples = np.frombuffer(frames, dtype=np.int16)
    lsb_bits = (samples & 1).astype(np.uint8)

    chunk_size = 4096
    extracted_chunks = []
    tail = ""
    eof_len = len(EOF_DELIMITER)

    for start in range(0, len(lsb_bits), chunk_size):
        chunk_str = "".join(map(str, lsb_bits[start : start + chunk_size].tolist()))
        extracted_chunks.append(chunk_str)
        combined_tail = tail + chunk_str
        eof_pos = combined_tail.find(EOF_DELIMITER)
        if eof_pos != -1:
            end_index = start - len(tail) + eof_pos
            full_bits = "".join(extracted_chunks)
            return binary_to_text(full_bits[:end_index])
        tail = combined_tail[-(eof_len - 1) :] if eof_len > 1 else ""

    raise ValueError("No hidden message found in this audio file.")