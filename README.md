# File Merger

Merges multiple files of the same type into one output file. Works with PDF, Word, Excel, CSV, TXT, images, and audio/video.

## Setup

```bash
pip install -r requirements.txt
```

For audio/video (MP3, WAV, MP4, MOV) you also need [ffmpeg](https://ffmpeg.org/download.html) installed.

## Web UI

```bash
python app.py
```

Open http://localhost:5000

## Command Line

Put files in the `input/` folder, then run:

```bash
python merger.py
```

The merged file will be in the `output/` folder.

## Supported formats

pdf, excel, word, mp3, wav, mp4, mov, png, jpg, txt, csv

> PNG and JPG files get merged into a single multi-page PDF.
> Excel and CSV merges add a `_source_file` column to track where each row came from.
