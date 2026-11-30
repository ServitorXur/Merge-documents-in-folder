import os
import subprocess
import zipfile

IMAGE = ["png", "jpg", "webp", "gif", "bmp", "tiff"]
AUDIO = ["mp3", "wav", "ogg", "flac", "m4a"]
VIDEO = ["mp4", "mov", "webm", "mkv", "avi"]
TABLE = ["csv", "xlsx", "json"]

# Source format -> formats it can become, grouped for display
GROUPS = {
    "Images":       {e: [t for t in IMAGE if t != e] + ["pdf"] for e in IMAGE},
    "Audio":        {e: [t for t in AUDIO if t != e] for e in AUDIO},
    "Video":        {e: [t for t in VIDEO if t != e] + ["mp3", "wav", "gif"] for e in VIDEO},
    "Spreadsheets": {e: [t for t in TABLE if t != e] + ["html"] for e in TABLE},
    "Documents":    {"pdf": ["txt", "png"], "docx": ["txt", "md"], "txt": ["docx"], "md": ["docx"]},
}
CONVERSIONS = {src: dst for group in GROUPS.values() for src, dst in group.items()}
ALIASES = {"jpeg": "jpg", "tif": "tiff"}


def ext_of(path):
    e = os.path.splitext(path)[1].lower().lstrip(".")
    return ALIASES.get(e, e)


def run_ffmpeg(src, dst):
    result = subprocess.run(["ffmpeg", "-y", "-i", src, dst], capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"ffmpeg error:\n{result.stderr[-800:]}")


def read_table(src, e):
    import pandas as pd
    return {"csv": pd.read_csv, "xlsx": pd.read_excel, "json": pd.read_json}[e](src)


def convert(src, target, out_dir):
    """Convert one file to `target` format inside out_dir. Returns the output path."""
    src_ext, target = ext_of(src), target.lower()
    if target not in CONVERSIONS.get(src_ext, []):
        raise ValueError(f"Can't convert .{src_ext} to .{target}")

    stem = os.path.splitext(os.path.basename(src))[0]
    dst = os.path.join(out_dir, f"{stem}.{target}")

    if src_ext in IMAGE:
        from PIL import Image
        img = Image.open(src)
        if target in ("jpg", "pdf", "bmp") and img.mode != "RGB":
            img = img.convert("RGB")  # these formats have no alpha channel
        img.save(dst)
    elif src_ext in AUDIO or src_ext in VIDEO:
        run_ffmpeg(src, dst)
    elif src_ext in TABLE:
        df = read_table(src, src_ext)
        if target == "csv":
            df.to_csv(dst, index=False)
        elif target == "xlsx":
            df.to_excel(dst, index=False)
        elif target == "json":
            df.to_json(dst, orient="records", indent=2)
        else:
            df.to_html(dst, index=False)
    elif src_ext == "pdf" and target == "txt":
        from pypdf import PdfReader
        text = "\n\n".join(page.extract_text() or "" for page in PdfReader(src).pages)
        with open(dst, "w", encoding="utf-8") as f:
            f.write(text)
    elif src_ext == "pdf" and target == "png":
        import pypdfium2 as pdfium
        pdf = pdfium.PdfDocument(src)
        dst = os.path.join(out_dir, f"{stem}-pages.zip")
        with zipfile.ZipFile(dst, "w") as z:
            for i, page in enumerate(pdf, 1):
                png = os.path.join(out_dir, f"{stem}-page-{i}.png")
                page.render(scale=2).to_pil().save(png)
                z.write(png, os.path.basename(png))
                os.remove(png)
    elif src_ext == "docx":
        from docx import Document
        paragraphs = Document(src).paragraphs
        with open(dst, "w", encoding="utf-8") as f:
            if target == "md":
                for p in paragraphs:
                    level = p.style.name.replace("Heading ", "") if p.style.name.startswith("Heading ") else ""
                    f.write(("#" * int(level) + " " if level.isdigit() else "") + p.text + "\n\n")
            else:
                f.write("\n".join(p.text for p in paragraphs))
    else:  # txt / md -> docx
        from docx import Document
        doc = Document()
        with open(src, encoding="utf-8", errors="replace") as f:
            for line in f.read().splitlines():
                heading = len(line) - len(line.lstrip("#"))
                if src_ext == "md" and 0 < heading <= 6 and line[heading:heading + 1] == " ":
                    doc.add_heading(line[heading + 1:], level=heading)
                else:
                    doc.add_paragraph(line)
        doc.save(dst)

    return dst
