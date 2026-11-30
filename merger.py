import os
import sys
import glob
import shutil

SUPPORTED_TYPES = {
    "pdf":   [".pdf"],
    "excel": [".xlsx", ".xls"],
    "word":  [".docx", ".doc"],
    "mov":   [".mov"],
    "mp4":   [".mp4"],
    "mp3":   [".mp3"],
    "wav":   [".wav"],
    "flac":  [".flac"],
    "png":   [".png"],
    "jpg":   [".jpg", ".jpeg"],
    "webp":  [".webp"],
    "txt":   [".txt"],
    "md":    [".md"],
    "csv":   [".csv"],
}

INPUT_DIR  = os.path.join(os.path.dirname(__file__), "input")
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "output")


def get_files(extensions):
    files = []
    for ext in extensions:
        files.extend(glob.glob(os.path.join(INPUT_DIR, f"*{ext}")))
    return sorted(files)


def check_mixed_types(files, extensions):
    for f in files:
        if os.path.splitext(f)[1].lower() not in extensions:
            return False
    return True


def merge_pdf(files, output_path):
    from pypdf import PdfWriter, PdfReader
    writer = PdfWriter()
    for f in files:
        reader = PdfReader(f)
        for page in reader.pages:
            writer.add_page(page)
    with open(output_path, "wb") as out:
        writer.write(out)


def merge_excel(files, output_path):
    import pandas as pd
    frames = []
    for f in files:
        df = pd.read_excel(f)
        df.insert(0, "_source_file", os.path.basename(f))
        frames.append(df)
    combined = pd.concat(frames, ignore_index=True)
    combined.to_excel(output_path, index=False)


def merge_word(files, output_path):
    from docx import Document
    merged = Document()
    for i, f in enumerate(files):
        doc = Document(f)
        for element in doc.element.body:
            merged.element.body.append(element)
        if i < len(files) - 1:
            merged.add_page_break()
    merged.save(output_path)


def merge_audio_video(files, output_path, file_type):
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


def merge_images(files, output_path):
    from PIL import Image
    images = [Image.open(f).convert("RGB") for f in files]
    images[0].save(output_path, save_all=True, append_images=images[1:])


def merge_text(files, output_path):
    with open(output_path, "w", encoding="utf-8") as out:
        for i, f in enumerate(files):
            out.write(f"{'='*60}\n")
            out.write(f"FILE: {os.path.basename(f)}\n")
            out.write(f"{'='*60}\n")
            with open(f, "r", encoding="utf-8", errors="replace") as src:
                out.write(src.read())
            if i < len(files) - 1:
                out.write("\n\n")


def merge_csv(files, output_path):
    import pandas as pd
    frames = []
    for f in files:
        df = pd.read_csv(f)
        df.insert(0, "_source_file", os.path.basename(f))
        frames.append(df)
    combined = pd.concat(frames, ignore_index=True)
    combined.to_csv(output_path, index=False)


def dispatch_merge(file_type, files, output_path):
    if file_type == "pdf":
        merge_pdf(files, output_path)
    elif file_type == "excel":
        merge_excel(files, output_path)
    elif file_type == "word":
        merge_word(files, output_path)
    elif file_type in ("mov", "mp4"):
        merge_audio_video(files, output_path, file_type)
    elif file_type in ("mp3", "wav", "flac"):
        merge_audio_video(files, output_path, file_type)
    elif file_type in ("png", "jpg", "webp"):
        merge_images(files, output_path)
    elif file_type in ("txt", "md"):
        merge_text(files, output_path)
    elif file_type == "csv":
        merge_csv(files, output_path)


OUTPUT_EXTS = {
    "pdf": "pdf", "excel": "xlsx", "word": "docx",
    "mov": "mov", "mp4": "mp4", "mp3": "mp3", "wav": "wav", "flac": "flac",
    "png": "pdf", "jpg": "pdf", "webp": "pdf",
    "txt": "txt", "md": "md", "csv": "csv",
}


def output_filename(file_type):
    return os.path.join(OUTPUT_DIR, f"merged.{OUTPUT_EXTS[file_type]}")


def convert_folder():
    from converter import CONVERSIONS, convert, ext_of
    target = input("Convert input files to which format? (e.g. pdf, mp3, xlsx): ").strip().lower().lstrip(".")
    files = sorted(f for f in glob.glob(os.path.join(INPUT_DIR, "*")) if target in CONVERSIONS.get(ext_of(f), []))
    if not files:
        print(f"\n  ✗ No files in the input folder can be converted to .{target}.")
        return
    for f in files:
        try:
            out = convert(f, target, OUTPUT_DIR)
            print(f"  ✓ {os.path.basename(f)} → {os.path.basename(out)}")
        except Exception as e:
            print(f"  ✗ {os.path.basename(f)}: {e}")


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
        choice = input("Enter file type to merge, 'convert', or 'quit': ").strip().lower()

        if choice in ("quit", "exit", "q"):
            print("Goodbye!")
            sys.exit(0)

        if choice == "convert":
            convert_folder()
            continue

        if choice not in SUPPORTED_TYPES:
            print(f"\n  ✗ '{choice}' is not a supported type. Please try again.")
            continue

        extensions = SUPPORTED_TYPES[choice]
        files = get_files(extensions)

        if not files:
            print(f"\n  ✗ No {choice.upper()} files found in the input folder.")
            print(f"    Please add files to: {INPUT_DIR}")
            continue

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
