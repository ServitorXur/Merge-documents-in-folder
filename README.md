# File Merger

A small Flask app and command-line tool that **merges** files of the same type into one, and **converts** files between 23 formats.

- **Merge** PDFs, Word documents, spreadsheets, text, images, audio and video. Drop files in, get a single file back.
- **Convert** images, audio, video, spreadsheets and documents. Drop several files in and they come back as a zip.

## What converts to what

| From | To |
|------|----|
| **Images**: PNG, JPG, WEBP, GIF, BMP, TIFF | any other image format, or PDF |
| **Audio**: MP3, WAV, OGG, FLAC, M4A | any other audio format |
| **Video**: MP4, MOV, WEBM, MKV, AVI | any other video format, MP3, WAV, or animated GIF |
| **Spreadsheets**: CSV, XLSX, JSON | any other of the three, or an HTML table |
| **PDF** | TXT (extracted text), PNG (one image per page, zipped) |
| **DOCX** | TXT, Markdown (headings kept) |
| **TXT / Markdown** | DOCX (Markdown headings become Word headings) |

## What merges

| Format | Result |
|--------|--------|
| PDF | One PDF with every page in order |
| Word (DOCX) | One document, with a page break between each file |
| Excel / CSV | One sheet, plus a `_source_file` column showing where each row came from |
| TXT / Markdown | One file, with a header before each source file |
| PNG / JPG / WEBP | One multi-page PDF |
| MP3 / WAV / FLAC / MP4 / MOV | One continuous track or video |

Files merge in filename order.

## Setup

```bash
pip install -r requirements.txt
```

Audio and video need [ffmpeg](https://ffmpeg.org/download.html) on your `PATH`.

## Web app

```bash
python app.py
```

Open http://localhost:5000. Pick **Merge** or **Convert**, drop in your files, and the result downloads straight away. Uploads are stored in a temporary folder that's deleted after each request.

## Command line

Put files in the `input/` folder, then run:

```bash
python merger.py
```

Type a file type (such as `pdf`) to merge every matching file, or type `convert` and pick a target format to convert everything in the folder that can become that format. Results go to `output/`.

## Tests

```bash
python test_converter.py
```

Runs every conversion family and the web routes end to end.

## Deploying

`Procfile` and `render.yaml` are set up for [Render](https://render.com) with gunicorn. Audio and video conversion only works on hosts that have ffmpeg installed.

## Project layout

```
app.py              Flask routes: /merge and /convert
merger.py           Merge logic and the command-line interface
converter.py        Conversion table and conversion logic
templates/          The web page
test_converter.py   End-to-end checks
```
