#!/usr/bin/env python3
"""
PDF to Word (.docx) converter — Matrix edition.

A Tkinter GUI with a black + green "Matrix" theme, including an animated
digital-rain background. Falls back to a plain CLI if you pass arguments.

Modes:
    GUI:  python pdf_to_docx.py
    CLI:  python pdf_to_docx.py input.pdf [output.docx]
    Force GUI with args:  python pdf_to_docx.py --gui

Dependencies:
    pip install pdf2docx
    (Tkinter ships with Python on Windows/macOS;
     on Debian/Ubuntu:  sudo apt install python3-tk)
"""

from __future__ import annotations

import argparse
import random
import string
import sys
import threading
from pathlib import Path


# ---------------------------------------------------------------------------
# Theme
# ---------------------------------------------------------------------------
BG          = "#000000"   # pure black
FG          = "#00FF41"   # classic matrix green
FG_DIM      = "#008F11"   # dim/secondary green
FG_BRIGHT   = "#39FF7A"   # head-of-stream brighter green
ACCENT      = "#003B00"   # deep green for entry backgrounds
DANGER      = "#FF3131"   # for errors

MONO_FONT   = ("Consolas", 11)
MONO_BOLD   = ("Consolas", 11, "bold")
TITLE_FONT  = ("Consolas", 22, "bold")
SMALL_FONT  = ("Consolas", 9)


# ---------------------------------------------------------------------------
# Core conversion
# ---------------------------------------------------------------------------
def convert(pdf_path: Path, docx_path: Path, start: int = 0, end: int | None = None) -> None:
    """Convert a single PDF to a .docx file. Raises on failure."""
    from pdf2docx import Converter  # imported lazily so --help works without it

    if not pdf_path.is_file():
        raise FileNotFoundError(f"Input file not found: {pdf_path}")

    docx_path.parent.mkdir(parents=True, exist_ok=True)

    cv = Converter(str(pdf_path))
    try:
        cv.convert(str(docx_path), start=start, end=end)
    finally:
        cv.close()


# ---------------------------------------------------------------------------
# Matrix-rain animated background
# ---------------------------------------------------------------------------
class MatrixRain:
    """
    Lightweight digital-rain animation drawn on a tk.Canvas.

    Works as a background by being placed at relx=0,rely=0,relwidth=1,relheight=1
    behind the rest of the widgets.
    """

    GLYPHS = string.ascii_letters + string.digits + "@#$%&*<>?/\\|+="

    def __init__(self, canvas, font=("Consolas", 14, "bold"),
                 cell_w: int = 14, cell_h: int = 16,
                 frame_ms: int = 70):
        self.canvas = canvas
        self.font = font
        self.cell_w = cell_w
        self.cell_h = cell_h
        self.frame_ms = frame_ms

        self.columns: list[dict] = []
        self._running = True
        self._last_w = 0
        self._last_h = 0

        # Re-init columns on resize.
        self.canvas.bind("<Configure>", self._on_resize)
        self.canvas.after(self.frame_ms, self._tick)

    def stop(self) -> None:
        self._running = False

    # ---------- internals -------------------------------------------------
    def _on_resize(self, event) -> None:
        if event.width == self._last_w and event.height == self._last_h:
            return
        self._last_w = event.width
        self._last_h = event.height

        n_cols = max(1, event.width // self.cell_w)
        rows = max(1, event.height // self.cell_h)

        self.columns = []
        for c in range(n_cols):
            self.columns.append({
                "x": c * self.cell_w + self.cell_w // 2,
                "head": random.randint(-rows, 0),
                "speed": random.choice([1, 1, 1, 2]),
                "length": random.randint(rows // 3, rows),
                "rows": rows,
                "glyphs": [random.choice(self.GLYPHS) for _ in range(rows + 5)],
                "next_swap": random.randint(2, 8),
            })

    def _tick(self) -> None:
        if not self._running:
            return
        try:
            self._draw_frame()
        except Exception:
            # Canvas may have been destroyed during shutdown – just stop.
            self._running = False
            return
        self.canvas.after(self.frame_ms, self._tick)

    def _draw_frame(self) -> None:
        c = self.canvas
        c.delete("rain")
        for col in self.columns:
            head = col["head"]
            length = col["length"]
            rows = col["rows"]

            # Occasionally swap a glyph in the trail for a "scrambling" feel.
            col["next_swap"] -= 1
            if col["next_swap"] <= 0:
                idx = random.randint(0, len(col["glyphs"]) - 1)
                col["glyphs"][idx] = random.choice(self.GLYPHS)
                col["next_swap"] = random.randint(2, 8)

            for i in range(length):
                row = head - i
                if row < 0 or row >= rows:
                    continue
                ch = col["glyphs"][row % len(col["glyphs"])]
                if i == 0:
                    color = FG_BRIGHT       # head – brightest
                elif i < 3:
                    color = FG              # near head – classic green
                elif i < length // 2:
                    color = FG_DIM          # mid trail
                else:
                    color = "#004A00"       # tail – almost black-green
                c.create_text(
                    col["x"], row * self.cell_h + self.cell_h // 2,
                    text=ch, fill=color, font=self.font, tags="rain",
                )

            # Advance.
            col["head"] += col["speed"]
            if col["head"] - length > rows:
                col["head"] = random.randint(-rows // 2, 0)
                col["length"] = random.randint(rows // 3, rows)
                col["speed"] = random.choice([1, 1, 1, 2])


# ---------------------------------------------------------------------------
# GUI
# ---------------------------------------------------------------------------
def run_gui() -> None:
    import tkinter as tk
    from tkinter import filedialog, messagebox

    # Friendly popup if pdf2docx is missing.
    try:
        import pdf2docx  # noqa: F401
    except ImportError:
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror(
            "Missing dependency",
            "The 'pdf2docx' package is not installed.\n\n"
            "Install it with:\n    pip install pdf2docx",
        )
        root.destroy()
        sys.exit(1)

    root = tk.Tk()
    root.title("PDF → DOCX :: MATRIX")
    root.geometry("680x420")
    root.minsize(620, 380)
    root.configure(bg=BG)

    # ---- Animated background -----------------------------------------------
    bg_canvas = tk.Canvas(root, bg=BG, highlightthickness=0, bd=0)
    bg_canvas.place(relx=0, rely=0, relwidth=1, relheight=1)
    rain = MatrixRain(bg_canvas)

    # ---- Foreground panel (transparent-looking via same colors) ------------
    panel = tk.Frame(root, bg=BG, highlightthickness=1,
                     highlightbackground=FG, highlightcolor=FG)
    panel.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.92, relheight=0.86)

    # State
    pdf_var = tk.StringVar()
    docx_var = tk.StringVar()
    status_var = tk.StringVar(value="> awaiting input.pdf …")

    # ---- Helpers -----------------------------------------------------------
    def styled_button(parent, text, command):
        b = tk.Button(
            parent, text=text, command=command,
            bg=BG, fg=FG, activebackground=FG_DIM, activeforeground="#000000",
            font=MONO_BOLD, bd=1, relief="solid",
            highlightthickness=1, highlightbackground=FG, highlightcolor=FG_BRIGHT,
            cursor="hand2", padx=10, pady=4,
        )
        # Hover effect
        def on_enter(_e): b.configure(bg=FG_DIM, fg="#000000")
        def on_leave(_e): b.configure(bg=BG, fg=FG)
        b.bind("<Enter>", on_enter)
        b.bind("<Leave>", on_leave)
        return b

    def styled_entry(parent, textvariable):
        return tk.Entry(
            parent, textvariable=textvariable,
            bg=ACCENT, fg=FG, insertbackground=FG,
            font=MONO_FONT, relief="flat",
            disabledbackground=ACCENT, disabledforeground=FG_DIM,
            highlightthickness=1, highlightbackground=FG_DIM, highlightcolor=FG,
        )

    def styled_label(parent, text=None, **kw):
        return tk.Label(parent, text=text, bg=BG, fg=FG, font=MONO_FONT, **kw)

    def pick_pdf() -> None:
        path = filedialog.askopenfilename(
            title="Select a PDF file",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")],
        )
        if not path:
            return
        pdf_var.set(path)
        if not docx_var.get():
            docx_var.set(str(Path(path).with_suffix(".docx")))
        status_var.set("> target acquired. press [ CONVERT ] to proceed.")

    def pick_docx() -> None:
        initial = Path(pdf_var.get()).with_suffix(".docx").name if pdf_var.get() else "output.docx"
        path = filedialog.asksaveasfilename(
            title="Save Word file as…",
            defaultextension=".docx",
            initialfile=initial,
            filetypes=[("Word documents", "*.docx"), ("All files", "*.*")],
        )
        if path:
            docx_var.set(path)

    # ---- Progress bar (custom canvas) --------------------------------------
    progress_canvas = tk.Canvas(panel, height=16, bg=BG, highlightthickness=1,
                                highlightbackground=FG_DIM)
    progress_state = {"running": False, "x": 0}

    def progress_tick():
        if not progress_state["running"]:
            return
        progress_canvas.delete("bar")
        w = progress_canvas.winfo_width()
        h = progress_canvas.winfo_height()
        bar_w = max(60, w // 4)
        progress_state["x"] = (progress_state["x"] + 6) % (w + bar_w)
        x0 = progress_state["x"] - bar_w
        # Gradient-ish fill using stacked rectangles.
        steps = 12
        for i in range(steps):
            seg_w = bar_w / steps
            shade = int(0x40 + (0xFF - 0x40) * (i / max(1, steps - 1)))
            color = f"#00{shade:02X}41"
            progress_canvas.create_rectangle(
                x0 + i * seg_w, 0, x0 + (i + 1) * seg_w, h,
                fill=color, outline="", tags="bar",
            )
        progress_canvas.after(40, progress_tick)

    def progress_start():
        progress_state["running"] = True
        progress_tick()

    def progress_stop():
        progress_state["running"] = False
        progress_canvas.delete("bar")

    # ---- Conversion --------------------------------------------------------
    def do_convert() -> None:
        pdf_path = pdf_var.get().strip()
        docx_path = docx_var.get().strip()

        if not pdf_path:
            messagebox.showwarning("No input", "Please choose a PDF file first.")
            return
        if not docx_path:
            messagebox.showwarning("No output", "Please choose where to save the .docx file.")
            return

        for w in (btn_pdf, btn_docx, btn_convert):
            w.configure(state="disabled")
        progress_start()
        status_var.set("> decoding pdf stream … please stand by.")

        def worker() -> None:
            try:
                convert(Path(pdf_path), Path(docx_path))
                root.after(0, on_success)
            except Exception as exc:  # noqa: BLE001
                root.after(0, lambda: on_error(exc))

        def on_success() -> None:
            progress_stop()
            status_var.set(f"> success. wrote → {docx_path}")
            for w in (btn_pdf, btn_docx, btn_convert):
                w.configure(state="normal")
            messagebox.showinfo("Conversion complete", f"Saved to:\n{docx_path}")

        def on_error(exc: BaseException) -> None:
            progress_stop()
            status_lbl.configure(fg=DANGER)
            status_var.set(f"> ERROR :: {exc}")
            for w in (btn_pdf, btn_docx, btn_convert):
                w.configure(state="normal")
            # restore color after a moment
            root.after(2500, lambda: status_lbl.configure(fg=FG))
            messagebox.showerror("Conversion failed", str(exc))

        threading.Thread(target=worker, daemon=True).start()

    # ---- Layout ------------------------------------------------------------
    title = tk.Label(
        panel, text="THE  MATRIX  CONVERTER",
        bg=BG, fg=FG_BRIGHT, font=TITLE_FONT,
    )
    title.pack(pady=(18, 0))

    subtitle = tk.Label(
        panel, text="// pdf  ▶  docx  //  follow the white rabbit",
        bg=BG, fg=FG_DIM, font=SMALL_FONT,
    )
    subtitle.pack(pady=(2, 18))

    form = tk.Frame(panel, bg=BG)
    form.pack(fill="x", padx=24)

    styled_label(form, text="INPUT  >").grid(row=0, column=0, sticky="w", pady=4)
    e_pdf = styled_entry(form, pdf_var)
    e_pdf.grid(row=0, column=1, sticky="we", padx=8, pady=4, ipady=3)
    btn_pdf = styled_button(form, "BROWSE", pick_pdf)
    btn_pdf.grid(row=0, column=2, pady=4)

    styled_label(form, text="OUTPUT >").grid(row=1, column=0, sticky="w", pady=4)
    e_docx = styled_entry(form, docx_var)
    e_docx.grid(row=1, column=1, sticky="we", padx=8, pady=4, ipady=3)
    btn_docx = styled_button(form, "SAVE AS", pick_docx)
    btn_docx.grid(row=1, column=2, pady=4)

    form.columnconfigure(1, weight=1)

    btn_convert = styled_button(panel, ">>  CONVERT  <<", do_convert)
    btn_convert.configure(font=("Consolas", 13, "bold"), padx=20, pady=8)
    btn_convert.pack(pady=(20, 8))

    progress_canvas.pack(fill="x", padx=24, pady=(4, 12))

    status_lbl = tk.Label(
        panel, textvariable=status_var, bg=BG, fg=FG,
        font=MONO_FONT, anchor="w", justify="left", wraplength=600,
    )
    status_lbl.pack(fill="x", padx=24, pady=(0, 8))

    footer = tk.Label(
        panel, text="wake up, neo …",
        bg=BG, fg=FG_DIM, font=SMALL_FONT,
    )
    footer.pack(side="bottom", pady=(0, 8))

    # Make sure the rain stops cleanly on close.
    def on_close():
        rain.stop()
        root.destroy()
    root.protocol("WM_DELETE_WINDOW", on_close)

    root.mainloop()


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------
def run_cli(argv: list[str]) -> None:
    parser = argparse.ArgumentParser(description="Convert a PDF file to a Word .docx file.")
    parser.add_argument("input", type=Path, nargs="?", help="Path to the input PDF file")
    parser.add_argument(
        "output",
        type=Path,
        nargs="?",
        help="Path to the output .docx file (defaults to input name with .docx extension)",
    )
    parser.add_argument("--start", type=int, default=0, help="First page to convert (0-indexed, inclusive)")
    parser.add_argument("--end", type=int, default=None, help="Last page to convert (exclusive). Default: all pages")
    parser.add_argument("--gui", action="store_true", help="Force the GUI even if arguments are given")
    args = parser.parse_args(argv)

    if args.gui or args.input is None:
        run_gui()
        return

    pdf_path: Path = args.input.expanduser().resolve()
    docx_path: Path = (args.output.expanduser().resolve()
                       if args.output else pdf_path.with_suffix(".docx"))

    print(f"Converting: {pdf_path}  ->  {docx_path}")
    try:
        convert(pdf_path, docx_path, start=args.start, end=args.end)
    except ImportError:
        sys.exit("Missing dependency 'pdf2docx'. Install it with:  pip install pdf2docx")
    except Exception as exc:  # noqa: BLE001
        sys.exit(f"Conversion failed: {exc}")
    print("Done.")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
def main() -> None:
    if len(sys.argv) == 1:
        run_gui()
    else:
        run_cli(sys.argv[1:])


if __name__ == "__main__":
    main()
