import math
import os
import threading
from tkinter import filedialog, messagebox

import customtkinter as ctk

from core.audio_stego import decode_audio, encode_audio
from core.image_stego import decode_image, encode_image
from core.metrics import calculate_mse, calculate_psnr, check_capacity
from gui.components import FileSelectorCard, IntermediateStepsBox, MetricsDisplayCard


class MainWindow(ctk.CTk):
    def __init__(self):
        ctk.set_appearance_mode("System")
        ctk.set_default_color_theme("blue")
        super().__init__()

        self.title("Multimedia Steganography System")
        self.geometry("780x680")
        self.minsize(680, 600)

        self.max_capacity_bytes = None
        self._last_file_size = "-"

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)

        self._build_ui()

    def _build_ui(self):
        top_frame = ctk.CTkFrame(self)
        top_frame.grid(row=0, column=0, padx=16, pady=(16, 8), sticky="ew")
        top_frame.grid_columnconfigure((1, 3), weight=1)

        ctk.CTkLabel(
            top_frame, text="Media Type:", font=ctk.CTkFont(weight="bold")
        ).grid(row=0, column=0, padx=10, pady=10)
        self.media_selector = ctk.CTkSegmentedButton(
            top_frame, values=["Image PNG", "Audio WAV"], command=self._on_media_change
        )
        self.media_selector.set("Image PNG")
        self.media_selector.grid(row=0, column=1, padx=10, pady=10, sticky="ew")

        ctk.CTkLabel(
            top_frame, text="Operation:", font=ctk.CTkFont(weight="bold")
        ).grid(row=0, column=2, padx=10, pady=10)
        self.op_selector = ctk.CTkSegmentedButton(
            top_frame, values=["Encode", "Decode"], command=self._on_op_change
        )
        self.op_selector.set("Encode")
        self.op_selector.grid(row=0, column=3, padx=10, pady=10, sticky="ew")

        self.file_card = FileSelectorCard(self, on_file_select=self._on_file_selected)
        self.file_card.grid(row=1, column=0, padx=16, pady=8, sticky="ew")

        msg_frame = ctk.CTkFrame(self)
        msg_frame.grid(row=2, column=0, padx=16, pady=8, sticky="ew")
        msg_frame.grid_columnconfigure(0, weight=1)

        header_row = ctk.CTkFrame(msg_frame, fg_color="transparent")
        header_row.grid(row=0, column=0, padx=10, pady=(8, 2), sticky="ew")
        header_row.grid_columnconfigure(0, weight=1)

        self.msg_label = ctk.CTkLabel(
            header_row, text="Secret Message:", font=ctk.CTkFont(weight="bold")
        )
        self.msg_label.grid(row=0, column=0, sticky="w")

        self.char_counter_lbl = ctk.CTkLabel(
            header_row,
            text="0 bytes",
            font=ctk.CTkFont(size=12),
            text_color="gray",
        )
        self.char_counter_lbl.grid(row=0, column=1, sticky="e")

        self.secret_textbox = ctk.CTkTextbox(msg_frame, height=90)
        self.secret_textbox.grid(row=1, column=0, padx=10, pady=(0, 10), sticky="ew")
        self.secret_textbox.bind("<KeyRelease>", lambda _e: self._update_char_counter())
        

        self.execute_btn = ctk.CTkButton(
            msg_frame,
            text="Execute Encode",
            height=38,
            font=ctk.CTkFont(size=14, weight="bold"),
            command=self._execute,
        )
        self.execute_btn.grid(row=2, column=0, padx=10, pady=(0, 10), sticky="ew")

        self.steps_box = IntermediateStepsBox(self)
        self.steps_box.grid(row=3, column=0, padx=16, pady=8, sticky="nsew")

        self.metrics_card = MetricsDisplayCard(self)
        self.metrics_card.grid(row=4, column=0, padx=16, pady=(8, 16), sticky="ew")

    def _get_media_key(self) -> str:
        return "image" if self.media_selector.get() == "Image PNG" else "audio"

    

    def _update_char_counter(self):
        msg = self.secret_textbox.get("1.0", "end-1c")
        if self.op_selector.get() == "Decode":
            self.char_counter_lbl.configure(text="", text_color="gray")
            return

        used_bytes = len(msg.encode("utf-8")) + (2 if msg else 0)
        if self.max_capacity_bytes is not None:
            color = "red" if used_bytes > self.max_capacity_bytes else "gray"
            self.char_counter_lbl.configure(
                text=f"{used_bytes} / {self.max_capacity_bytes} bytes",
                text_color=color,
            )
        else:
            self.char_counter_lbl.configure(
                text=f"{used_bytes} bytes", text_color="gray"
            )

    def _on_media_change(self, value):
        self.max_capacity_bytes = None
        self._last_file_size = "-"
        self.file_card.set_media_type(value)
        self.steps_box.clear()
        self.metrics_card.update_metrics()
        self._update_char_counter()

    def _on_op_change(self, value):
        self.execute_btn.configure(text=f"Execute {value}")
        self.steps_box.clear()
        cap_text = (
            f"{self.max_capacity_bytes} bytes"
            if self.max_capacity_bytes is not None
            else "-"
        )
        self.metrics_card.update_metrics(
            capacity=cap_text, file_size=self._last_file_size, mse="-", psnr="-"
        )

        self.secret_textbox.configure(state="normal")
        self.secret_textbox.delete("1.0", "end")
        if value == "Decode":
            self.msg_label.configure(text="Decoded Secret Message:")
            self.secret_textbox.configure(state="disabled")
        else:
            self.msg_label.configure(text="Secret Message:")

        self._update_char_counter()

    def _on_file_selected(self, path):
        try:
            self.steps_box.clear()
            if self.op_selector.get() == "Decode":
                self.secret_textbox.configure(state="normal")
                self.secret_textbox.delete("1.0", "end")
                self.secret_textbox.configure(state="disabled")

            media_key = self._get_media_key()
            cap_info = check_capacity(path, "", media_type=media_key)
            self.max_capacity_bytes = cap_info["max_bytes"]
            self._last_file_size = f"{cap_info['file_size_bytes'] / 1024:.2f} KB"
            self.metrics_card.update_metrics(
                capacity=f"{self.max_capacity_bytes} bytes",
                file_size=self._last_file_size,
            )
            self._update_char_counter()
        except Exception as e:
            messagebox.showerror("File Error", f"Failed to read file metadata:\n{e}")

    def _set_busy(self, busy: bool):
        state = "disabled" if busy else "normal"
        self.media_selector.configure(state=state)
        self.op_selector.configure(state=state)
        self.file_card.browse_btn.configure(state=state)
        if busy:
            self.execute_btn.configure(state="disabled", text="Processing...")
        else:
            op = self.op_selector.get()
            self.execute_btn.configure(state="normal", text=f"Execute {op}")

    def _execute(self):
        in_path = self.file_card.selected_path
        if not in_path or not os.path.exists(in_path):
            messagebox.showwarning("Missing Input", "Please select a media file first.")
            return

        media = self.media_selector.get()
        media_key = self._get_media_key()
        operation = self.op_selector.get()

        if operation == "Encode":
            secret_msg = self.secret_textbox.get("1.0", "end-1c")
            if not secret_msg.strip():
                messagebox.showwarning(
                    "Invalid Input", "Please enter a secret message to hide."
                )
                return

            try:
                cap_info = check_capacity(in_path, secret_msg, media_type=media_key)
            except Exception as e:
                messagebox.showerror("Capacity Error", f"Failed to check capacity:\n{e}")
                return

            if not cap_info["fits"]:
                messagebox.showerror(
                    "Capacity Exceeded",
                    f"Message ({cap_info['required_bytes']} bytes) exceeds maximum file capacity ({cap_info['max_bytes']} bytes).",
                )
                return

            ext = ".png" if media == "Image PNG" else ".wav"
            out_path = filedialog.asksaveasfilename(
                title="Save Stego File",
                defaultextension=ext,
                filetypes=[(media, f"*{ext}")],
            )
            if not out_path:
                return

            if os.path.normcase(os.path.abspath(in_path)) == os.path.normcase(
                os.path.abspath(out_path)
            ):
                messagebox.showwarning(
                    "Invalid Output Path",
                    "Please choose a different file name so the original file is not overwritten.",
                )
                return

            self._set_busy(True)
            threading.Thread(
                target=self._run_encode,
                args=(in_path, secret_msg, out_path, media_key, cap_info["max_bytes"]),
                daemon=True,
            ).start()
        else:
            self._set_busy(True)
            threading.Thread(
                target=self._run_decode,
                args=(in_path, media_key),
                daemon=True,
            ).start()

    def _run_encode(self, in_path, secret_msg, out_path, media_key, max_bytes):
        try:
            if media_key == "image":
                res = encode_image(in_path, secret_msg, out_path)
            else:
                res = encode_audio(in_path, secret_msg, out_path)

            mse_val = calculate_mse(in_path, out_path, media_type=media_key)
            psnr_val = calculate_psnr(in_path, out_path, media_type=media_key)
            file_size_kb = f"{os.path.getsize(out_path) / 1024:.2f} KB"
            psnr_text = "∞ dB" if math.isinf(psnr_val) else f"{psnr_val:.2f} dB"

            def on_success():
                self.steps_box.update_steps(
                    res.get("text_bits", ""),
                    res.get("sample_before", []),
                    res.get("sample_after", []),
                )
                self.metrics_card.update_metrics(
                    capacity=f"{max_bytes} bytes",
                    file_size=file_size_kb,
                    mse=f"{mse_val:.6f}",
                    psnr=psnr_text,
                )
                self._set_busy(False)
                messagebox.showinfo(
                    "Success", "Message encoded and stego file saved successfully!"
                )

            self.after(0, on_success)
        except Exception as e:
            err_msg = str(e)
            self.after(0, lambda: self._on_error(err_msg))

    def _run_decode(self, in_path, media_key):
        try:
            if media_key == "image":
                decoded_text = decode_image(in_path)
            else:
                decoded_text = decode_audio(in_path)

            def on_success():
                self.secret_textbox.configure(state="normal")
                self.secret_textbox.delete("1.0", "end")
                self.secret_textbox.insert("1.0", decoded_text)
                self.secret_textbox.configure(state="disabled")
                self.steps_box.clear()
                self._set_busy(False)
                messagebox.showinfo("Success", "Secret message extracted successfully!")

            self.after(0, on_success)
        except Exception as e:
            err_msg = str(e)
            self.after(0, lambda: self._on_error(err_msg))

    def _on_error(self, err_msg: str):
        self._set_busy(False)
        messagebox.showerror("Execution Error", f"An error occurred:\n{err_msg}")