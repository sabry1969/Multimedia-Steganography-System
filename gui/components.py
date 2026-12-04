import os
from tkinter import filedialog
import customtkinter as ctk
from PIL import Image


class FileSelectorCard(ctk.CTkFrame):
    def __init__(self, master, on_file_select=None, **kwargs):
        super().__init__(master, **kwargs)
        self.on_file_select = on_file_select
        self.selected_path = ""
        self.media_type = "Image PNG"
        self._preview_image = None

        self.grid_columnconfigure(1, weight=1)

        self.label = ctk.CTkLabel(
            self, text="Selected File:", font=ctk.CTkFont(weight="bold")
        )
        self.label.grid(row=0, column=0, padx=10, pady=10, sticky="w")

        self.path_entry = ctk.CTkEntry(
            self, placeholder_text="No file selected...", state="readonly"
        )
        self.path_entry.grid(row=0, column=1, padx=5, pady=10, sticky="ew")

        self.browse_btn = ctk.CTkButton(
            self, text="Browse", width=100, command=self._browse
        )
        self.browse_btn.grid(row=0, column=2, padx=10, pady=10)

        self.preview_label = ctk.CTkLabel(self, text="", width=64, height=64)
        self.preview_label.grid(row=0, column=3, padx=(0, 10), pady=8)
        self.preview_label.grid_remove()

    def set_media_type(self, media_type: str):
        self.media_type = media_type
        self.clear()

    def clear(self):
        self.selected_path = ""
        self.path_entry.configure(state="normal")
        self.path_entry.delete(0, "end")
        self.path_entry.configure(state="readonly")
        self._preview_image = None
        self.preview_label.configure(image=None, text="")
        self.preview_label.grid_remove()

    def _update_preview(self, path: str):
        if self.media_type == "Image PNG":
            try:
                with Image.open(path) as img:
                    thumb = img.convert("RGB").copy()
                    thumb.thumbnail((64, 64))
                self._preview_image = ctk.CTkImage(
                    light_image=thumb, dark_image=thumb, size=thumb.size
                )
                self.preview_label.configure(image=self._preview_image, text="")
                self.preview_label.grid()
            except Exception:
                self._preview_image = None
                self.preview_label.configure(image=None, text="⚠ Invalid")
                self.preview_label.grid()
        else:
            self._preview_image = None
            self.preview_label.configure(image=None, text="🎵 WAV")
            self.preview_label.grid()

    def _browse(self):
        if self.media_type == "Image PNG":
            filetypes = [("PNG Images", "*.png")]
        else:
            filetypes = [("WAV Audio", "*.wav")]

        path = filedialog.askopenfilename(title="Select Media File", filetypes=filetypes)
        if path:
            self.selected_path = path
            self.path_entry.configure(state="normal")
            self.path_entry.delete(0, "end")
            self.path_entry.insert(0, os.path.basename(path))
            self.path_entry.configure(state="readonly")
            self._update_preview(path)
            if self.on_file_select:
                self.on_file_select(path)


class IntermediateStepsBox(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self.title_label = ctk.CTkLabel(
            self,
            text="Intermediate Steps (Binary & LSB Samples)",
            font=ctk.CTkFont(size=14, weight="bold"),
        )
        self.title_label.grid(row=0, column=0, padx=10, pady=(8, 4), sticky="w")

        self.textbox = ctk.CTkTextbox(
            self, height=130, font=ctk.CTkFont(family="Consolas", size=12)
        )
        self.textbox.grid(row=1, column=0, padx=10, pady=(0, 10), sticky="nsew")
        self.textbox.configure(state="disabled")

    def update_steps(self, text_bits: str, sample_before, sample_after):
        self.textbox.configure(state="normal")
        self.textbox.delete("1.0", "end")
        preview_bits = text_bits[:128] + ("..." if len(text_bits) > 128 else "")
        content = (
            f"text_bits:\n  {preview_bits}\n\n"
            f"sample_before:\n  {sample_before}\n\n"
            f"sample_after:\n  {sample_after}"
        )
        self.textbox.insert("1.0", content)
        self.textbox.configure(state="disabled")

    def clear(self):
        self.textbox.configure(state="normal")
        self.textbox.delete("1.0", "end")
        self.textbox.configure(state="disabled")


class MetricsDisplayCard(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.grid_columnconfigure((0, 1, 2, 3), weight=1)

        self.capacity_lbl = self._add_metric(0, "Capacity", "-")
        self.size_lbl = self._add_metric(1, "File Size", "-")
        self.mse_lbl = self._add_metric(2, "MSE", "-")
        self.psnr_lbl = self._add_metric(3, "PSNR", "-")

    def _add_metric(self, col: int, title: str, default_val: str):
        frame = ctk.CTkFrame(self, fg_color="transparent")
        frame.grid(row=0, column=col, padx=6, pady=8, sticky="ew")
        ctk.CTkLabel(
            frame, text=title, font=ctk.CTkFont(size=12), text_color="gray"
        ).pack()
        val_lbl = ctk.CTkLabel(
            frame, text=default_val, font=ctk.CTkFont(size=14, weight="bold")
        )
        val_lbl.pack()
        return val_lbl

    def update_metrics(self, capacity="-", file_size="-", mse="-", psnr="-"):
        self.capacity_lbl.configure(text=str(capacity))
        self.size_lbl.configure(text=str(file_size))
        self.mse_lbl.configure(text=str(mse))
        self.psnr_lbl.configure(text=str(psnr))