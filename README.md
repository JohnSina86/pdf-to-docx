# PDF → DOCX :: Matrix Edition

A small Python utility that converts **PDF files into Word `.docx`** documents, with a Matrix-themed Tkinter GUI (animated digital rain, glowing green terminal vibes) and a no-frills CLI mode for scripting.

![theme](https://img.shields.io/badge/theme-matrix-00FF41?style=flat-square&labelColor=000000)
![python](https://img.shields.io/badge/python-3.10%2B-00FF41?style=flat-square&labelColor=000000)
![license](https://img.shields.io/badge/license-MIT-00FF41?style=flat-square&labelColor=000000)

---

## Features

- **GUI mode** with a black + green Matrix theme
  - Animated digital-rain background (auto-resizes with the window)
  - File picker for the input PDF and a save dialog for the output `.docx`
  - Custom-styled buttons, entries, and a sweeping progress bar
  - Terminal-flavored status line (`> decoding pdf stream …`)
  - Conversion runs in a background thread — UI stays responsive
- **CLI mode** for batch / scripting use
- **Layout-preserving conversion** powered by [`pdf2docx`](https://github.com/dothinking/pdf2docx) (keeps tables, images, columns, and most styling)
- **Page-range support** (`--start`, `--end`) when used from the command line
- **Single-file script** — easy to read, easy to bundle into an `.exe`

---

## Requirements

- Python **3.10+**
- [`pdf2docx`](https://pypi.org/project/pdf2docx/) (pulls in `PyMuPDF` and `python-docx`)
- Tkinter
  - Windows / macOS: ships with the standard Python installer
  - Debian / Ubuntu: `sudo apt install python3-tk`

Install the Python deps:

```bash
pip install pdf2docx
```

---

## Usage

### GUI

```bash
python pdf_to_docx.py
```

1. Click **BROWSE** and pick a PDF.
2. The output path auto-fills next to the input — change it with **SAVE AS** if you like.
3. Click **>>  CONVERT  <<** and watch the rain.

### CLI

```bash
# Output goes next to the input (same name, .docx extension)
python pdf_to_docx.py mydoc.pdf

# Explicit output path
python pdf_to_docx.py mydoc.pdf out/converted.docx

# Convert only pages 2–5 (0-indexed; --end is exclusive)
python pdf_to_docx.py mydoc.pdf --start 1 --end 5

# Force the GUI even if you pass arguments
python pdf_to_docx.py --gui
```

---

## Building a standalone executable

Bundle everything into a single double-clickable `.exe` (Windows) or binary (macOS/Linux) with **PyInstaller**:

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name MatrixPDF2DOCX pdf_to_docx.py
```

The result lands in `dist/MatrixPDF2DOCX.exe`. If you hit missing-module errors at runtime (PyMuPDF is the usual culprit), include all the deps explicitly:

```bash
pyinstaller --onefile --windowed --name MatrixPDF2DOCX ^
  --collect-all pdf2docx ^
  --collect-all fitz ^
  --collect-all docx ^
  --collect-all fontTools ^
  pdf_to_docx.py
```

> **Note**
> Build on the OS you're targeting — a Windows `.exe` must be built on Windows.

---

## Notes & limitations

- Scanned / image-only PDFs convert as images. For real text, OCR them first (e.g. `ocrmypdf input.pdf input_ocr.pdf`) and convert the OCR'd file.
- Very complex layouts (newspaper-style multi-column with floating figures) may need manual cleanup in Word.
- The Matrix rain runs at ~14 FPS and is intentionally lightweight — CPU usage stays minimal.

---

## Project structure

```
.
├── pdf_to_docx.py     # Single-file script: GUI + CLI + converter
└── README.md
```

---

## License

MIT — do whatever you like with it.

---

> *"There is no spoon. There is only `python pdf_to_docx.py`."*
