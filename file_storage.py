import os
from datetime import datetime
from typing import Dict
from uuid import uuid4

from werkzeug.datastructures import FileStorage
from werkzeug.utils import secure_filename


ALLOWED_EXTENSIONS = {
    "png",
    "jpg",
    "jpeg",
    "pdf",
}


def is_allowed_file(filename: str) -> bool:
    if "." not in filename:
        return False
    extension = filename.rsplit(".", 1)[1].lower()
    return extension in ALLOWED_EXTENSIONS


def generate_timestamped_unique_name(original_filename: str) -> str:
    """Generate a filename like 20250101_123045_123456_abcdef12.ext"""
    safe_name = secure_filename(original_filename)
    _, ext = os.path.splitext(safe_name)
    ext = ext.lower()

    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S_%f")
    unique_id = uuid4().hex[:12]
    return f"{timestamp}_{unique_id}{ext}"


def save_uploaded_file(upload_dir: str, uploaded_file: FileStorage) -> Dict[str, str]:
    """
    Save the uploaded file to upload_dir using a timestamp + unique ID filename.

    Returns metadata including the final filename and absolute save path.
    Raises ValueError if file type is not allowed or filename is missing.
    """
    if uploaded_file is None or not uploaded_file.filename:
        raise ValueError("No selected file")

    if not is_allowed_file(uploaded_file.filename):
        raise ValueError("File type not allowed")

    os.makedirs(upload_dir, exist_ok=True)

    final_name = generate_timestamped_unique_name(uploaded_file.filename)
    save_path = os.path.join(upload_dir, final_name)
    uploaded_file.save(save_path)

    saved_at = datetime.utcnow().isoformat() + "Z"

    return {
        "filename": final_name,
        "absolute_path": save_path,
        "saved_at": saved_at,
        "original_filename": uploaded_file.filename,
        "content_type": getattr(uploaded_file, "mimetype", ""),
    }

