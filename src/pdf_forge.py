#!/usr/bin/env python3
"""PDF Forge - Drag & Drop PDF merger, reorder, and compressor"""

import os
import sys
import subprocess
import threading
import queue
import shutil
from pathlib import Path

# Ensure virtual environment packages are available
_script_dir = Path(__file__).parent.parent
# Linux/macOS path (using glob for version-agnostic lookup)
_venv_lib_posix = list(_script_dir.glob("test_env/lib/python*/site-packages"))
# Windows path
_venv_site_win = _script_dir / "test_env" / "Lib" / "site-packages"

if _venv_lib_posix and _venv_lib_posix[0].exists():
    sys.path.insert(0, str(_venv_lib_posix[0]))
elif _venv_site_win.exists():
    sys.path.insert(0, str(_venv_site_win))

import tkinter as tk
from tkinter import ttk, filedialog, messagebox

from tkinterdnd2 import DND_FILES, TkinterDnD
from pypdf import PdfWriter, PdfReader


# ─── PDF utilities ────────────────────────────────────────────────────────────

def merge_pdfs(input_paths: list[Path], output_path: Path,
               progress_cb=None) -> None:
    """Merge multiple PDFs into one using pypdf."""
    writer = PdfWriter()
    total = len(input_paths)
    for i, path in enumerate(input_paths):
        reader = PdfReader(str(path))
        for page in reader.pages:
            writer.add_page(page)
        if progress_cb:
            progress_cb(int((i + 1) / total * 90))
    with open(output_path, "wb") as f:
        writer.write(f)
    if progress_cb:
        progress_cb(100)


def compress_pdf_pypdf(input_path: Path, output_path: Path) -> tuple[bool, str]:
    """Compress PDF using native pypdf methods (lossless). No external dependency."""
    try:
        reader = PdfReader(input_path)
        writer = PdfWriter()
        for page in reader.pages:
            writer.add_page(page)
        
        # pypdf's built-in compression (removes duplicate objects, compresses streams)
        writer.compress_identical_objects()
        for page in writer.pages:
            page.compress_content_streams()
            
        with open(output_path, "wb") as f:
            writer.write(f)
        return True, ""
    except Exception as e:
        return False, str(e)


def compress_pdf_gs(input_path: Path, output_path: Path,
                    quality: str = "/ebook") -> tuple[bool, str]:
    """Compress a single PDF. Uses ghostscript if available, else falls back to pypdf."""
    # Detect Ghostscript executable name
    gs_cmd = "gs"
    if not shutil.which(gs_cmd):
        for alt in ["gswin64c", "gswin32c"]:
            if shutil.which(alt):
                gs_cmd = alt
                break
            
    # Fallback to pypdf if GS is missing or quality is 'lossless'
    if not shutil.which(gs_cmd) or quality == "lossless":
        return compress_pdf_pypdf(input_path, output_path)
    
    cmd = [
        gs_cmd, "-dBATCH", "-dNOPAUSE", "-q",
        "-sDEVICE=pdfwrite",
        "-dCompatibilityLevel=1.4",
        f"-dPDFSETTINGS={quality}",
        f"-sOutputFile={output_path}",
        str(input_path),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        return False, result.stderr.strip()
    return True, ""


def fmt_size(path: Path) -> str:
    """Return human-readable file size string."""
    size = path.stat().st_size
    if size >= 1_048_576:
        return f"{size / 1_048_576:.1f} MB"
    return f"{size / 1024:.0f} KB"


# ─── UI ───────────────────────────────────────────────────────────────────────

COLORS = {
    "bg":       "#1e1e2e",
    "surface":  "#313244",
    "surface2": "#45475a",
    "fg":       "#cdd6f4",
    "muted":    "#6c7086",
    "accent":   "#89b4fa",
    "green":    "#a6e3a1",
    "red":      "#f38ba8",
    "yellow":   "#f9e2af",
    "select":   "#89b4fa",
}

QUALITY_OPTIONS = [
    ("Screen  –  smallest file  (~72 dpi)",   "/screen"),
    ("eBook   –  balanced        (~150 dpi)",  "/ebook"),
    ("Printer –  high quality   (~300 dpi)",   "/printer"),
]


class QualityDialog(tk.Toplevel):
    """Modal dialog for selecting ghostscript compression quality."""

    def __init__(self, parent):
        super().__init__(parent)
        self.result = None

        self.title("Compression Level")
        self.geometry("360x220")
        self.configure(bg=COLORS["bg"])
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        # Center over parent
        self.update_idletasks()
        px, py = parent.winfo_x(), parent.winfo_y()
        pw, ph = parent.winfo_width(), parent.winfo_height()
        x = px + (pw - 360) // 2
        y = py + (ph - 220) // 2
        self.geometry(f"+{x}+{y}")

        # Check for Ghostscript to decide which options to show
        gs_found = any(shutil.which(cmd) for cmd in ["gs", "gswin64c", "gswin32c"])

        label_text = "Select compression quality:"
        if not gs_found:
            label_text = "Ghostscript not found.\nUsing basic compression (Lossless only):"
            
        tk.Label(self, text=label_text,
                 bg=COLORS["bg"], fg=COLORS["fg"] if gs_found else COLORS["yellow"],
                 font=("sans-serif", 10), justify="left").pack(pady=(20, 8), padx=24, anchor="w")

        self._var = tk.StringVar(value="/ebook" if gs_found else "lossless")
        
        options = QUALITY_OPTIONS if gs_found else [("Basic   –  Lossless compression", "lossless")]
        
        for label, value in options:
            tk.Radiobutton(
                self, text=label, variable=self._var, value=value,
                bg=COLORS["bg"], fg=COLORS["fg"],
                selectcolor=COLORS["surface"],
                activebackground=COLORS["bg"], activeforeground=COLORS["accent"],
                font=("monospace", 10),
            ).pack(anchor="w", padx=32, pady=3)

        btn_row = tk.Frame(self, bg=COLORS["bg"])
        btn_row.pack(pady=18, padx=24, fill="x")
        tk.Button(btn_row, text="Cancel",
                  bg=COLORS["surface2"], fg=COLORS["fg"], relief="flat",
                  padx=14, pady=6,
                  command=self.destroy).pack(side="right", padx=(8, 0))
        tk.Button(btn_row, text="  OK  ",
                  bg=COLORS["accent"], fg=COLORS["bg"], relief="flat",
                  padx=14, pady=6, font=("sans-serif", 11, "bold"),
                  command=self._ok).pack(side="right")

        self.wait_window()

    def _ok(self):
        self.result = self._var.get()
        self.destroy()


class PDFForgeApp(TkinterDnD.Tk):
    """Main application window."""

    def __init__(self):
        super().__init__()
        self.title("PDF Forge")
        self.geometry("720x580")
        self.minsize(540, 420)
        self.configure(bg=COLORS["bg"])

        self._pdfs: list[Path] = []          # ordered list of PDF paths
        self._task_queue: queue.Queue = queue.Queue()

        self._build_ui()
        self._setup_dnd()
        self._poll_queue()

    # ── UI construction ───────────────────────────────────────────────────────

    def _build_ui(self):
        root = tk.Frame(self, bg=COLORS["bg"], padx=22, pady=18)
        root.pack(fill="both", expand=True)

        # Title row
        title_row = tk.Frame(root, bg=COLORS["bg"])
        title_row.pack(fill="x", pady=(0, 14))
        tk.Label(title_row, text="PDF Forge",
                 bg=COLORS["bg"], fg=COLORS["accent"],
                 font=("sans-serif", 20, "bold")).pack(side="left")

        # Drop zone
        self._drop_zone = tk.Frame(root, bg=COLORS["surface"],
                                   cursor="hand2")
        self._drop_zone.pack(fill="x", pady=(0, 12), ipady=16)
        self._drop_lbl = tk.Label(
            self._drop_zone,
            text="⊕   Drop PDF files here  ·  or click to browse",
            bg=COLORS["surface"], fg=COLORS["muted"],
            font=("sans-serif", 12),
        )
        self._drop_lbl.pack(pady=4)
        for w in (self._drop_zone, self._drop_lbl):
            w.bind("<Button-1>", lambda _e: self._browse())
            w.bind("<Enter>",    lambda _e: self._drop_zone.config(bg="#3b3d52") or
                                            self._drop_lbl.config(bg="#3b3d52"))
            w.bind("<Leave>",    lambda _e: self._drop_zone.config(bg=COLORS["surface"]) or
                                            self._drop_lbl.config(bg=COLORS["surface"]))

        # List + side buttons
        mid = tk.Frame(root, bg=COLORS["bg"])
        mid.pack(fill="both", expand=True, pady=(0, 10))

        list_frame = tk.Frame(mid, bg=COLORS["surface"])
        list_frame.pack(side="left", fill="both", expand=True)

        sb = ttk.Scrollbar(list_frame, orient="vertical")
        sb.pack(side="right", fill="y")

        self._lb = tk.Listbox(
            list_frame,
            yscrollcommand=sb.set,
            bg=COLORS["surface"], fg=COLORS["fg"],
            selectbackground=COLORS["select"], selectforeground=COLORS["bg"],
            font=("monospace", 11),
            relief="flat", bd=0,
            activestyle="none",
            cursor="hand2",
            height=13,
        )
        self._lb.pack(side="left", fill="both", expand=True, padx=10, pady=8)
        sb.config(command=self._lb.yview)

        # Side order/delete buttons
        side = tk.Frame(mid, bg=COLORS["bg"])
        side.pack(side="right", padx=(12, 0), fill="y", pady=4)
        tk.Label(side, text="Order", bg=COLORS["bg"], fg=COLORS["muted"],
                 font=("sans-serif", 9)).pack(pady=(0, 6))
        for label, cmd in [("▲", self._move_up), ("▼", self._move_down)]:
            self._side_btn(side, label, cmd).pack(pady=2)
        tk.Label(side, text="", bg=COLORS["bg"]).pack(pady=4)
        self._side_btn(side, "✕", self._remove_sel,
                       fg=COLORS["red"]).pack(pady=2)

        # Status
        self._status = tk.StringVar(value="No files loaded")
        tk.Label(root, textvariable=self._status,
                 bg=COLORS["bg"], fg=COLORS["muted"],
                 font=("sans-serif", 10), anchor="w").pack(fill="x", pady=(0, 4))

        # Progress bar (hidden until needed)
        self._prog_var = tk.IntVar(value=0)
        self._prog = ttk.Progressbar(root, variable=self._prog_var, maximum=100)

        # Action buttons row
        btns = tk.Frame(root, bg=COLORS["bg"])
        btns.pack(fill="x", pady=(8, 0))
        self._action_btn(btns, "Clear",    COLORS["red"],    self._clear).pack(side="left", padx=(0, 8))
        self._action_btn(btns, "Export",   COLORS["green"],  self._export).pack(side="left", padx=(0, 8))
        self._action_btn(btns, "Compress", COLORS["yellow"], self._compress).pack(side="left")

    def _side_btn(self, parent, text, cmd, fg=None):
        return tk.Button(
            parent, text=text, command=cmd,
            bg=COLORS["surface2"], fg=fg or COLORS["fg"],
            relief="flat", padx=8, pady=6, width=3,
            activebackground=COLORS["accent"], activeforeground=COLORS["bg"],
            font=("sans-serif", 11),
        )

    def _action_btn(self, parent, text, color, cmd):
        return tk.Button(
            parent, text=text, command=cmd,
            bg=color, fg=COLORS["bg"],
            relief="flat", padx=18, pady=8,
            activebackground=COLORS["accent"], activeforeground=COLORS["bg"],
            font=("sans-serif", 11, "bold"),
        )

    # ── Drag-and-drop ─────────────────────────────────────────────────────────

    def _setup_dnd(self):
        for widget in (self, self._lb, self._drop_zone, self._drop_lbl):
            widget.drop_target_register(DND_FILES)
            widget.dnd_bind("<<Drop>>", self._on_drop)

    def _on_drop(self, event):
        files = self.tk.splitlist(event.data)
        self._add_paths(files)

    # ── File management ───────────────────────────────────────────────────────

    def _browse(self):
        files = filedialog.askopenfilenames(
            title="Select PDF files",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")],
        )
        if files:
            self._add_paths(files)

    def _add_paths(self, raw_paths):
        added = 0
        for raw in raw_paths:
            p = Path(raw)
            if p.suffix.lower() == ".pdf" and p.is_file() and p not in self._pdfs:
                self._pdfs.append(p)
                added += 1
        self._refresh()
        if added:
            self._set_status(f"{len(self._pdfs)} file(s) loaded  (+{added} added)")

    def _refresh(self):
        self._lb.delete(0, "end")
        for i, p in enumerate(self._pdfs):
            self._lb.insert("end", f"  {i+1:02d}  {p.name}  [{fmt_size(p)}]")

    def _set_status(self, msg: str):
        self._status.set(msg)

    def _sel_idx(self):
        sel = self._lb.curselection()
        return sel[0] if sel else None

    def _move_up(self):
        idx = self._sel_idx()
        if idx is None or idx == 0:
            return
        self._pdfs[idx], self._pdfs[idx - 1] = self._pdfs[idx - 1], self._pdfs[idx]
        self._refresh()
        self._lb.selection_set(idx - 1)
        self._lb.see(idx - 1)

    def _move_down(self):
        idx = self._sel_idx()
        if idx is None or idx >= len(self._pdfs) - 1:
            return
        self._pdfs[idx], self._pdfs[idx + 1] = self._pdfs[idx + 1], self._pdfs[idx]
        self._refresh()
        self._lb.selection_set(idx + 1)
        self._lb.see(idx + 1)

    def _remove_sel(self):
        idx = self._sel_idx()
        if idx is None:
            return
        self._pdfs.pop(idx)
        self._refresh()
        if self._pdfs:
            new = min(idx, len(self._pdfs) - 1)
            self._lb.selection_set(new)
        n = len(self._pdfs)
        self._set_status(f"{n} file(s) loaded" if n else "No files loaded")

    # ── Actions ───────────────────────────────────────────────────────────────

    def _clear(self):
        if not self._pdfs:
            return
        if messagebox.askyesno("Clear", "Remove all registered PDFs?",
                               parent=self):
            self._pdfs.clear()
            self._refresh()
            self._set_status("No files loaded")

    def _export(self):
        if not self._pdfs:
            messagebox.showwarning("Export", "No PDFs registered.", parent=self)
            return
        out = filedialog.asksaveasfilename(
            title="Save merged PDF as…",
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")],
        )
        if not out:
            return
        out_path = Path(out)
        self._show_progress()

        def worker():
            try:
                def cb(pct):
                    self._task_queue.put(("progress", pct))
                merge_pdfs(list(self._pdfs), out_path, progress_cb=cb)
                size = fmt_size(out_path)
                self._task_queue.put(("done_export", out_path, size))
            except Exception as exc:
                self._task_queue.put(("error", str(exc)))

        threading.Thread(target=worker, daemon=True).start()

    def _compress(self):
        if not self._pdfs:
            messagebox.showwarning("Compress", "No PDFs registered.", parent=self)
            return
        out_dir_str = filedialog.askdirectory(
            title="Select output folder for compressed PDFs")
        if not out_dir_str:
            return
        out_dir = Path(out_dir_str)

        dlg = QualityDialog(self)
        quality = dlg.result
        if quality is None:
            return

        self._show_progress()

        paths = list(self._pdfs)

        def worker():
            results = []
            n = len(paths)
            for i, p in enumerate(paths):
                out = out_dir / f"{p.stem}_compressed.pdf"
                ok, err = compress_pdf_gs(p, out, quality)
                if ok:
                    orig = p.stat().st_size
                    new  = out.stat().st_size
                    ratio = max(0.0, (1 - new / orig) * 100) if orig else 0.0
                    results.append(f"✓  {p.name}  →  {ratio:.0f}% smaller")
                else:
                    results.append(f"✗  {p.name}  →  failed: {err[:60]}")
                self._task_queue.put(("progress", int((i + 1) / n * 100)))
            self._task_queue.put(("done_compress", out_dir, results))

        threading.Thread(target=worker, daemon=True).start()

    # ── Thread-safe queue polling ─────────────────────────────────────────────

    def _show_progress(self):
        self._prog_var.set(0)
        self._prog.pack(fill="x", pady=(4, 0))

    def _hide_progress(self):
        self._prog.pack_forget()
        self._prog_var.set(0)

    def _poll_queue(self):
        """Called periodically on the main thread to process worker results."""
        try:
            while True:
                msg = self._task_queue.get_nowait()
                tag = msg[0]

                if tag == "progress":
                    self._prog_var.set(msg[1])

                elif tag == "done_export":
                    _, out_path, size = msg
                    self._hide_progress()
                    self._set_status(f"Exported → {out_path.name}  [{size}]")
                    messagebox.showinfo(
                        "Export complete",
                        f"Saved to:\n{out_path}\n\nFile size: {size}",
                        parent=self,
                    )

                elif tag == "done_compress":
                    _, out_dir, results = msg
                    self._hide_progress()
                    self._set_status("Compression complete")
                    body = "\n".join(results)
                    messagebox.showinfo(
                        "Compress complete",
                        f"{body}\n\nSaved to:\n{out_dir}",
                        parent=self,
                    )

                elif tag == "error":
                    self._hide_progress()
                    self._set_status("Operation failed")
                    messagebox.showerror("Error", msg[1], parent=self)

        except queue.Empty:
            pass
        finally:
            self.after(80, self._poll_queue)


# ─── Entry point ──────────────────────────────────────────────────────────────

def main():
    app = PDFForgeApp()
    app.mainloop()


if __name__ == "__main__":
    main()
