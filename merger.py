import os
import sys
import glob
import shutil

# ─────────────────────────────────────────────
# Supported types and their extensions
# ─────────────────────────────────────────────
SUPPORTED_TYPES = {
    "pdf":   [".pdf"],
    "excel": [".xlsx", ".xls"],
    "word":  [".docx", ".doc"],
    "mov":   [".mov"],
    "mp4":   [".mp4"],
    "mp3":   [".mp3"],
    "wav":   [".wav"],
    "png":   [".png"],
    "jpg":   [".jpg", ".jpeg"],
    "txt":   [".txt"],
    "csv":   [".csv"],
}

INPUT_DIR  = os.path.join(os.path.dirname(__file__), "input")
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "output")


# ─────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────
def get_files(extensions: list[str]) -> list[str]:
    files = []
    for ext in extensions:
        files.extend(glob.glob(os.path.join(INPUT_DIR, f"*{ext}")))
    return sorted(files)


def check_mixed_types(files: list[str], extensions: list[str]) -> bool:
    """Return True if every file matches the expected extensions."""
    for f in files:
        if os.path.splitext(f)[1].lower() not in extensions:
            return False
    return True


# ─────────────────────────────────────────────
# Merge functions
# ─────────────────────────────────────────────
def merge_pdf(files: list[str], output_path: str):
    from pypdf import PdfWriter, PdfReader
    writer = PdfWriter()
    for f in files:
        reader = PdfReader(f)
        for page in reader.pages:
            writer.add_page(page)
    with open(output_path, "wb") as out:
        writer.write(out)


def merge_excel(files: list[str], output_path: str):
    import pandas as pd
    frames = []
    for f in files:
        df = pd.read_excel(f)
        df.insert(0, "_source_file", os.path.basename(f))
        frames.append(df)
    combined = pd.concat(frames, ignore_index=True)
    combined.to_excel(output_path, index=False)


def merge_word(files: list[str], output_path: str):
    from docx import Document
    merged = Document()
    for i, f in enumerate(files):
        doc = Document(f)
        for element in doc.element.body:
            merged.element.body.append(element)
        if i < len(files) - 1:
            merged.add_page_break()
    merged.save(output_path)


def merge_audio_video(files: list[str], output_path: str, file_type: str):
    """Use ffmpeg concat demuxer for audio/video files."""
    import tempfile, subprocess
    list_file = tempfile.mktemp(suffix=".txt")
    with open(list_file, "w") as lf:
        for f in files:
            lf.write(f"file '{os.path.abspath(f)}'\n")
    cmd = ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", list_file, "-c", "copy", output_path]
    result = subprocess.run(cmd, capture_output=True, text=True)
    os.remove(list_file)
    if result.returncode != 0:
        raise RuntimeError(f"ffmpeg error:\n{result.stderr}")


def merge_images(files: list[str], output_path: str):
    from PIL import Image
    images = [Image.open(f).convert("RGB") for f in files]
    images[0].save(output_path, save_all=True, append_images=images[1:])


def merge_text(files: list[str], output_path: str):
    with open(output_path, "w", encoding="utf-8") as out:
        for i, f in enumerate(files):
            out.write(f"{'='*60}\n")
            out.write(f"FILE: {os.path.basename(f)}\n")
            out.write(f"{'='*60}\n")
            with open(f, "r", encoding="utf-8", errors="replace") as src:
                out.write(src.read())
            if i < len(files) - 1:
                out.write("\n\n")


def merge_csv(files: list[str], output_path: str):
    import pandas as pd
    frames = []
    for f in files:
        df = pd.read_csv(f)
        df.insert(0, "_source_file", os.path.basename(f))
        frames.append(df)
    combined = pd.concat(frames, ignore_index=True)
    combined.to_csv(output_path, index=False)


# ─────────────────────────────────────────────
# Dispatch table
# ─────────────────────────────────────────────
def dispatch_merge(file_type: str, files: list[str], output_path: str):
    if file_type == "pdf":
        merge_pdf(files, output_path)
    elif file_type == "excel":
        merge_excel(files, output_path)
    elif file_type == "word":
        merge_word(files, output_path)
    elif file_type in ("mov", "mp4"):
        merge_audio_video(files, output_path, file_type)
    elif file_type in ("mp3", "wav"):
        merge_audio_video(files, output_path, file_type)
    elif file_type in ("png", "jpg"):
        merge_images(files, output_path)
    elif file_type == "txt":
        merge_text(files, output_path)
    elif file_type == "csv":
        merge_csv(files, output_path)


def output_filename(file_type: str) -> str:
    extensions = {
        "pdf": "pdf", "excel": "xlsx", "word": "docx",
        "mov": "mov", "mp4": "mp4", "mp3": "mp3", "wav": "wav",
        "png": "pdf",  # images merged into a multi-page PDF
        "jpg": "pdf",
        "txt": "txt", "csv": "csv",
    }
    return os.path.join(OUTPUT_DIR, f"merged.{extensions[file_type]}")


# ─────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────
def main():
    os.makedirs(INPUT_DIR, exist_ok=True)
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    print("╔══════════════════════════════════════╗")
    print("║         FILE MERGER UTILITY          ║")
    print("╚══════════════════════════════════════╝")
    print(f"\nInput folder : {INPUT_DIR}")
    print(f"Output folder: {OUTPUT_DIR}\n")

    print("Supported file types:")
    for key in SUPPORTED_TYPES:
        exts = ", ".join(SUPPORTED_TYPES[key])
        print(f"  • {key:<8}  ({exts})")

    while True:
        print()
        choice = input("Enter file type to merge (or 'quit' to exit): ").strip().lower()

        if choice in ("quit", "exit", "q"):
            print("Goodbye!")
            sys.exit(0)

        if choice not in SUPPORTED_TYPES:
            print(f"\n  ✗ '{choice}' is not a supported type. Please try again.")
            continue

        extensions = SUPPORTED_TYPES[choice]
        files = get_files(extensions)

        if not files:
            print(f"\n  ✗ No {choice.upper()} files found in the input folder.")
            print(f"    Please add files to: {INPUT_DIR}")
            continue

        # Check all files match the chosen type
        mismatched = [f for f in files if os.path.splitext(f)[1].lower() not in extensions]
        if mismatched:
            print(f"\n  ✗ Mismatched file types found in input folder:")
            for f in mismatched:
                print(f"    - {os.path.basename(f)}")
            print(f"    Expected only {choice.upper()} files. Please clean up the input folder and try again.")
            continue

        print(f"\n  Found {len(files)} file(s) to merge:")
        for f in files:
            print(f"    + {os.path.basename(f)}")

        if len(files) < 2:
            print("\n  ✗ Need at least 2 files to merge. Please add more files.")
            continue

        output_path = output_filename(choice)
        print(f"\n  Merging...")

        try:
            dispatch_merge(choice, files, output_path)
            print(f"  ✓ Done! Merged file saved to:\n    {output_path}")
        except ImportError as e:
            missing = str(e).split("'")[1] if "'" in str(e) else str(e)
            print(f"\n  ✗ Missing library: {missing}")
            print(f"    Install it with: pip install {missing}")
        except Exception as e:
            print(f"\n  ✗ Error during merge: {e}")

        print()
        again = input("Merge another type? (yes/no): ").strip().lower()
        if again not in ("yes", "y"):
            print("Goodbye!")
            break


if __name__ == "__main__":
    main()
