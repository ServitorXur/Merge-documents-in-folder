# File Merger Utility

Merge multiple files of the same type into one — from the command line.

## Setup

```bash
pip install -r requirements.txt
```

For audio/video merging (MOV, MP4, MP3, WAV), also install **ffmpeg**:
- macOS:   `brew install ffmpeg`
- Ubuntu:  `sudo apt install ffmpeg`
- Windows: https://ffmpeg.org/download.html

## Usage

1. Drop all files you want to merge into the **`input/`** folder.
2. Run the script:
   ```bash
   python merger.py
   ```
3. Choose a file type when prompted.
4. Your merged file appears in the **`output/`** folder.

## Supported Types

| Type  | Extensions         | Output              |
|-------|--------------------|---------------------|
| pdf   | .pdf               | merged.pdf          |
| excel | .xlsx, .xls        | merged.xlsx         |
| word  | .docx, .doc        | merged.docx         |
| mov   | .mov               | merged.mov          |
| mp4   | .mp4               | merged.mp4          |
| mp3   | .mp3               | merged.mp3          |
| wav   | .wav               | merged.wav          |
| png   | .png               | merged.pdf          |
| jpg   | .jpg, .jpeg        | merged.pdf          |
| txt   | .txt               | merged.txt          |
| csv   | .csv               | merged.csv          |

## Notes

- You need **at least 2 files** in the input folder to merge.
- All files in the input folder must match the chosen type — mixed types will be rejected with a clear error.
- Excel and CSV merges add a `_source_file` column so you know where each row came from.
- Images (PNG/JPG) are merged into a single multi-page PDF.
