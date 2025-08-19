import os
import json
from flask import Flask, request, jsonify, render_template, send_from_directory
from file_storage import save_uploaded_file
from ocr_service import extract_text_from_image
from llm import extract_medicine_candidates


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "images")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16 MB limit


@app.route("/", methods=["GET"]) 
def index():
    return render_template("upload.html")


@app.route("/upload", methods=["POST"]) 
def upload_file():
    if "file" not in request.files:
        return (
            jsonify({"error": "No file part named 'file' in the request"}),
            400,
        )

    uploaded_file = request.files["file"]
    try:
        meta = save_uploaded_file(app.config["UPLOAD_FOLDER"], uploaded_file)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    ocr_text = ""
    try:
        ocr_text = extract_text_from_image(meta["absolute_path"])
    except Exception as exc:
        print(f"OCR error: {exc}")

    medicines = []
    if ocr_text:
        try:
            medicines = extract_medicine_candidates(ocr_text)
        except Exception as exc:
            print(f"LLM error: {exc}")

    try:
        print(json.dumps(medicines, ensure_ascii=False, indent=2))
    except Exception:
        print(medicines)

    image_path = f"images/{meta['filename']}"

    accept_header = request.headers.get("Accept", "")
    wants_json = "application/json" in accept_header or request.args.get("json") == "1"

    if wants_json:
        return jsonify({
            "message": "Uploaded successfully",
            "filename": meta["filename"],
            "path": image_path,
            "saved_at": meta.get("saved_at"),
            "original_filename": meta.get("original_filename"),
            "content_type": meta.get("content_type"),
            "ocr_text": ocr_text,
            "medicines": medicines,
        })

    return render_template(
        "result.html",
        image_url=f"/{image_path}",
        filename=meta["filename"],
        ocr_text=ocr_text,
        medicines=medicines,
    )


@app.route("/images/<path:filename>")
def serve_image(filename: str):
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename)


if __name__ == "__main__":
    app.run(debug=True)

