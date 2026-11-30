"""Quick end-to-end check: python test_converter.py (audio/video checks need ffmpeg)."""
import os
import shutil
import tempfile
import zipfile

from converter import convert
from app import app


def main():
    tmp = tempfile.mkdtemp()
    try:
        from PIL import Image
        import pandas as pd
        from docx import Document

        png = os.path.join(tmp, "pic.png")
        Image.new("RGBA", (40, 30), (35, 70, 176, 128)).save(png)
        for t in ["jpg", "webp", "gif", "bmp", "tiff", "pdf"]:
            assert os.path.getsize(convert(png, t, tmp)) > 0, t

        pdf = os.path.join(tmp, "pic.pdf")
        with zipfile.ZipFile(convert(pdf, "png", tmp)) as z:
            assert z.namelist() == ["pic-page-1.png"]
        convert(pdf, "txt", tmp)

        csv = os.path.join(tmp, "data.csv")
        pd.DataFrame({"a": [1, 2], "b": ["x", "y"]}).to_csv(csv, index=False)
        xlsx = convert(csv, "xlsx", tmp)
        js = convert(xlsx, "json", tmp)
        assert pd.read_json(js).equals(pd.read_csv(csv))
        convert(csv, "html", tmp)

        md = os.path.join(tmp, "notes.md")
        with open(md, "w") as f:
            f.write("# Title\n\nHello\n")
        docx = convert(md, "docx", tmp)
        assert Document(docx).paragraphs[0].style.name == "Heading 1"
        with open(convert(docx, "md", tmp)) as f:
            assert f.read().startswith("# Title")

        try:
            convert(csv, "mp3", tmp)
            raise AssertionError("expected ValueError")
        except ValueError:
            pass

        if shutil.which("ffmpeg"):
            wav = os.path.join(tmp, "tone.wav")
            os.system(f'ffmpeg -loglevel error -y -f lavfi -i sine=d=0.5 "{wav}"')
            assert os.path.getsize(convert(wav, "mp3", tmp)) > 0

        # Web routes: merge detects type, convert returns a zip for several files
        client = app.test_client()
        assert client.get("/").status_code == 200
        with open(png, "rb") as a, open(png, "rb") as b:
            r = client.post("/merge", data={"files": [(a, "a.png"), (b, "b.png")]})
        assert r.status_code == 200 and r.headers["Content-Disposition"].endswith("merged.pdf")
        with open(png, "rb") as a, open(csv, "rb") as b:
            r = client.post("/merge", data={"files": [(a, "a.png"), (b, "b.csv")]})
        assert r.status_code == 400
        with open(png, "rb") as a, open(png, "rb") as b:
            r = client.post("/convert", data={"target": "jpg", "files": [(a, "a.png"), (b, "b.png")]})
        assert r.status_code == 200 and r.headers["Content-Disposition"].endswith("converted-jpg.zip")

        print("All checks passed")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
