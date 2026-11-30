import os
import shutil
import tempfile
import zipfile
from flask import Flask, render_template, request, send_file, jsonify, after_this_request
from werkzeug.utils import secure_filename
from merger import SUPPORTED_TYPES, OUTPUT_EXTS, dispatch_merge
from converter import GROUPS, CONVERSIONS, convert

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 500 * 1024 * 1024

EXT_TO_TYPE = {ext: t for t, exts in SUPPORTED_TYPES.items() for ext in exts}


@app.route("/")
def index():
    return render_template("index.html", groups=GROUPS, conversions=CONVERSIONS,
                           merge_exts=sorted({e.lstrip(".") for e in EXT_TO_TYPE}))


def save_uploads(tmp):
    """Save uploaded files into tmp/input. Returns their paths, or raises ValueError."""
    uploaded = request.files.getlist("files")
    if not uploaded:
        raise ValueError("Add at least one file")
    input_dir = os.path.join(tmp, "input")
    os.makedirs(input_dir)
    paths = []
    for f in uploaded:
        name = secure_filename(f.filename)
        if not name:
            raise ValueError("Invalid filename")
        path = os.path.join(input_dir, name)
        f.save(path)
        paths.append(path)
    return paths


def respond(tmp, work):
    """Run work() -> output path inside tmp; send the file, always cleaning tmp up."""
    try:
        output_path = work()
    except ValueError as e:
        shutil.rmtree(tmp, ignore_errors=True)
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        shutil.rmtree(tmp, ignore_errors=True)
        return jsonify({"error": str(e)}), 500

    @after_this_request
    def _cleanup(response):
        shutil.rmtree(tmp, ignore_errors=True)
        return response

    return send_file(output_path, as_attachment=True, download_name=os.path.basename(output_path))


@app.route("/merge", methods=["POST"])
def merge():
    tmp = tempfile.mkdtemp()

    def work():
        paths = save_uploads(tmp)
        if len(paths) < 2:
            raise ValueError("Add at least 2 files to merge")
        types = {EXT_TO_TYPE.get(os.path.splitext(p)[1].lower()) for p in paths}
        if None in types:
            raise ValueError("One or more files are in a format that can't be merged")
        if len(types) > 1:
            raise ValueError("All files must be the same format to merge them")
        file_type = types.pop()
        output_path = os.path.join(tmp, f"merged.{OUTPUT_EXTS[file_type]}")
        dispatch_merge(file_type, sorted(paths), output_path)
        return output_path

    return respond(tmp, work)


@app.route("/convert", methods=["POST"])
def convert_files():
    tmp = tempfile.mkdtemp()
    target = request.form.get("target", "").lower().strip()

    def work():
        paths = save_uploads(tmp)
        out_dir = os.path.join(tmp, "output")
        os.makedirs(out_dir)
        outputs = [convert(p, target, out_dir) for p in paths]
        if len(outputs) == 1:
            return outputs[0]
        zip_path = os.path.join(tmp, f"converted-{target}.zip")
        with zipfile.ZipFile(zip_path, "w") as z:
            for o in outputs:
                z.write(o, os.path.basename(o))
        return zip_path

    return respond(tmp, work)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
