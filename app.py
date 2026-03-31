import os
import shutil
import tempfile
from flask import Flask, render_template, request, send_file, jsonify, after_this_request
from werkzeug.utils import secure_filename
from merger import SUPPORTED_TYPES, dispatch_merge

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 500 * 1024 * 1024

OUTPUT_EXTS = {
    "pdf": "pdf", "excel": "xlsx", "word": "docx",
    "mov": "mov", "mp4": "mp4", "mp3": "mp3", "wav": "wav",
    "png": "pdf", "jpg": "pdf", "txt": "txt", "csv": "csv",
}


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/merge", methods=["POST"])
def merge():
    file_type = request.form.get("file_type", "").lower().strip()
    if not file_type or file_type not in SUPPORTED_TYPES:
        return jsonify({"error": f'Unsupported file type: "{file_type}"'}), 400

    uploaded = request.files.getlist("files")
    if len(uploaded) < 2:
        return jsonify({"error": "Need at least 2 files to merge"}), 400

    extensions = SUPPORTED_TYPES[file_type]
    tmp = tempfile.mkdtemp()

    try:
        input_dir = os.path.join(tmp, "input")
        os.makedirs(input_dir)

        saved_paths = []
        for f in uploaded:
            name = secure_filename(f.filename)
            if not name:
                shutil.rmtree(tmp, ignore_errors=True)
                return jsonify({"error": "Invalid filename"}), 400
            if not any(name.lower().endswith(ext) for ext in extensions):
                shutil.rmtree(tmp, ignore_errors=True)
                return jsonify({"error": f'"{name}" is not a valid {file_type.upper()} file'}), 400
            path = os.path.join(input_dir, name)
            f.save(path)
            saved_paths.append(path)

        out_name = f"merged.{OUTPUT_EXTS[file_type]}"
        output_path = os.path.join(tmp, out_name)
        dispatch_merge(file_type, sorted(saved_paths), output_path)

    except Exception as e:
        shutil.rmtree(tmp, ignore_errors=True)
        return jsonify({"error": str(e)}), 500

    @after_this_request
    def _cleanup(response):
        shutil.rmtree(tmp, ignore_errors=True)
        return response

    return send_file(output_path, as_attachment=True, download_name=out_name)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
