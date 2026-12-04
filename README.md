# Multimedia Steganography System

A Python desktop application for hiding and extracting UTF-8 secret messages inside **PNG images** and **16-bit PCM WAV audio files** using **Least Significant Bit (LSB)** steganography, with a **CustomTkinter GUI** that displays intermediate processing steps and objective quality metrics (**MSE**, **PSNR**, and **Capacity**).

---

## Key Features

- **Image LSB Steganography (`PNG`):** Lossless RGB pixel embedding using `Pillow` and `numpy` with early-stop decoding.
- **Audio LSB Steganography (`WAV`):** 16-bit PCM sample embedding using `wave` and `numpy` with chunked early-stop decoding.
- **Intermediate Steps Viewer:** Displays the converted binary bitstream (`text_bits`) and before/after sample pixel or audio values.
- **Quality & Capacity Metrics:** Computes **MSE**, **PSNR (dB)**, file size, and maximum payload capacity before encoding.
- **Responsive Desktop GUI:** Built with `customtkinter` featuring image thumbnail preview, live byte capacity counter, background threading (no UI freeze), and original-file overwrite protection.

---

## How LSB Steganography Works

1. **Text to Binary (`core/binary_utils.py`):** The UTF-8 secret message is converted into an 8-bit binary stream and terminated with a 16-bit `EOF_DELIMITER` (`1111111111111110`).
2. **Bit Embedding:** Each bit replaces the least significant bit of an RGB color channel (for PNG images) or a 16-bit audio sample (for WAV files). Changing only the LSB alters the pixel/sample value by at most $\pm 1$, making the modification imperceptible to human eyes and ears.
3. **Lossless Formats Only:** PNG and uncompressed 16-bit PCM WAV are used because lossy formats (JPEG, MP3) discard LSB data during compression.
4. **Extraction:** The decoder reads LSBs in chunks and stops as soon as `EOF_DELIMITER` is detected, reconstructing the original UTF-8 text.

---

## Project Structure

```text
Multimedia-Steganography-System/
├── assets/
│   ├── sample.png              # Sample RGB PNG cover image (554x554)
│   ├── sample.wav              # Sample 16-bit PCM WAV cover audio
│   ├── en/                     # Local demo folder for encoded outputs
│   └── de/                     # Local demo folder for decoded/test files
├── core/
│   ├── binary_utils.py         # UTF-8 text <-> binary + EOF_DELIMITER
│   ├── image_stego.py          # PNG LSB encode/decode + intermediate steps
│   ├── audio_stego.py          # WAV LSB encode/decode + intermediate steps
│   └── metrics.py              # MSE, PSNR, and payload capacity checker
├── gui/
│   ├── components.py           # File selector with preview, steps box, metrics card
│   └── main_window.py          # MainWindow (threaded execution, live byte counter)
├── screenshots/                # Application screenshots
├── main.py                     # Application entry point
└── requirements.txt            # Pillow, numpy, customtkinter
```

---

## Setup & Run

```bash
git clone https://github.com/sabry1969/Multimedia-Steganography-System.git
cd Multimedia-Steganography-System
pip install -r requirements.txt
python main.py
```

### Optional: Build Standalone `.exe` (Windows)
```bash
pip install pyinstaller
python -m PyInstaller --onefile --windowed --name "MultimediaSteganography" main.py
```
The executable will be generated inside `dist/MultimediaSteganography.exe`.

---

## Sample Results (`assets/sample.png` & `assets/sample.wav`)

| Cover File | Max Capacity | Test Message | MSE | PSNR |
| :--- | :--- | :--- | :--- | :--- |
| `assets/sample.png` | 115,093 bytes | `Hello Stego - تجربة عربي 2026` | `0.000185` | `85.47 dB` |
| `assets/sample.wav` | 9,864 bytes | `Hello Stego - تجربة عربي 2026` | `0.001901` | `117.52 dB` |

---

## Screenshots

### Encode Image (PNG)
![Encode Image](screenshots/encode_image.png)

### Decode Image (PNG)
![Decode Image](screenshots/decode_image.png)

### Encode Audio (WAV)
![Encode Audio](screenshots/encode_audio.png)