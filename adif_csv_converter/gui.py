"""Tkinter GUI for native packaged builds."""

from __future__ import annotations

from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from .converter import adif_to_csv, csv_to_adif


class ConverterApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("ADIF CSV Converter")
        self.minsize(560, 260)

        self.mode = tk.StringVar(value="adif_to_csv")
        self.source = tk.StringVar()
        self.destination = tk.StringVar()
        self.status = tk.StringVar(value="Ready")

        self._build()
        self._sync_destination_extension()

    def _build(self) -> None:
        root = ttk.Frame(self, padding=18)
        root.grid(row=0, column=0, sticky="nsew")
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)
        root.columnconfigure(1, weight=1)

        mode_frame = ttk.LabelFrame(root, text="Conversion")
        mode_frame.grid(row=0, column=0, columnspan=3, sticky="ew", pady=(0, 14))
        ttk.Radiobutton(
            mode_frame,
            text="ADIF to CSV",
            value="adif_to_csv",
            variable=self.mode,
            command=self._sync_destination_extension,
        ).grid(row=0, column=0, padx=10, pady=8)
        ttk.Radiobutton(
            mode_frame,
            text="CSV to ADIF",
            value="csv_to_adif",
            variable=self.mode,
            command=self._sync_destination_extension,
        ).grid(row=0, column=1, padx=10, pady=8)

        ttk.Label(root, text="Source").grid(row=1, column=0, sticky="w")
        ttk.Entry(root, textvariable=self.source).grid(row=1, column=1, sticky="ew", padx=8)
        ttk.Button(root, text="Browse...", command=self._choose_source).grid(row=1, column=2)

        ttk.Label(root, text="Destination").grid(row=2, column=0, sticky="w", pady=(10, 0))
        ttk.Entry(root, textvariable=self.destination).grid(row=2, column=1, sticky="ew", padx=8, pady=(10, 0))
        ttk.Button(root, text="Save As...", command=self._choose_destination).grid(row=2, column=2, pady=(10, 0))

        ttk.Button(root, text="Convert", command=self._convert).grid(row=3, column=2, sticky="e", pady=(18, 8))
        ttk.Label(root, textvariable=self.status).grid(row=4, column=0, columnspan=3, sticky="w")

    def _choose_source(self) -> None:
        if self.mode.get() == "adif_to_csv":
            filetypes = [("ADIF logs", "*.adi *.adif"), ("All files", "*.*")]
        else:
            filetypes = [("CSV spreadsheets", "*.csv"), ("All files", "*.*")]
        path = filedialog.askopenfilename(filetypes=filetypes)
        if path:
            self.source.set(path)
            self._sync_destination_extension()

    def _choose_destination(self) -> None:
        extension = ".csv" if self.mode.get() == "adif_to_csv" else ".adi"
        filetypes = [("CSV spreadsheet", "*.csv")] if extension == ".csv" else [("ADIF log", "*.adi")]
        path = filedialog.asksaveasfilename(defaultextension=extension, filetypes=filetypes)
        if path:
            self.destination.set(path)

    def _sync_destination_extension(self) -> None:
        source = self.source.get()
        if not source:
            return
        suffix = ".csv" if self.mode.get() == "adif_to_csv" else ".adi"
        self.destination.set(str(Path(source).with_suffix(suffix)))

    def _convert(self) -> None:
        source = self.source.get().strip()
        destination = self.destination.get().strip()
        if not source or not destination:
            messagebox.showerror("Missing file", "Choose both a source and destination file.")
            return
        try:
            if self.mode.get() == "adif_to_csv":
                count = adif_to_csv(source, destination)
            else:
                count = csv_to_adif(source, destination)
        except Exception as exc:
            messagebox.showerror("Conversion failed", str(exc))
            self.status.set("Conversion failed")
            return
        self.status.set(f"Converted {count} record(s).")
        messagebox.showinfo("Conversion complete", f"Converted {count} record(s).")


def main() -> None:
    app = ConverterApp()
    app.mainloop()


if __name__ == "__main__":
    main()
