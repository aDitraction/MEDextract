### Medicine OCR Extractor (Flask + docTR + LLM)

A small Flask app that:
- Accepts image uploads of prescriptions/labels
- Runs OCR using docTR (PyTorch)
- Extracts probable medicine names using an LLM (OpenRouter/OpenAI-compatible)
- Returns a web page or JSON with the detected text and ranked medicine candidates

---

## Features
- Image upload via web UI or HTTP API
- OCR with detection `db_resnet50` and handwriting-friendly recognition `sar_resnet31`
- LLM post-processing to extract and score medicine names
- Saves uploads under `images/` (ignored by Git)

---

## Requirements
- Python 3.10+
- pip
- Internet access (model weights + LLM API)
- Optional GPU/CUDA for faster OCR (PyTorch)

Installed via `requirements.txt`:
- Flask, Werkzeug
- python-doctr, torch, torchvision, Pillow
- openai (for OpenRouter/OpenAI-compatible client)
- python-dotenv

Optional (for PDF support with docTR):
- `pypdfium2`
- `weasyprint`

---

## Quickstart

### 1) Clone and create a virtual environment
```bash
# Windows (PowerShell)
python -m venv venv
venv\Scripts\Activate.ps1

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 2) Install dependencies
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

If you need PDF OCR, also install:
```bash
pip install pypdfium2 weasyprint
```

### 3) Configure environment
Create either a `.env` file or an `env` file in the project root. You can start from `env.example`:
```bash
# copy example
copy env.example env   # Windows
# or
cp env.example env     # macOS/Linux
```

Then set your API key (OpenRouter or OpenAI-compatible):
```
OPENROUTER_API_KEY=sk-...
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
```
The app will also accept `OPENAI_API_KEY` or `OPENROUTER_KEY` if set.

### 4) Run the server
```bash
python app.py
```
The app starts at `http://127.0.0.1:5000`.

---

## Usage

### Web UI
Open `http://127.0.0.1:5000/`, choose an image, and submit.

Supported file types by default: `png`, `jpg`, `jpeg`, `pdf`.

Max upload size: 16 MB (see `MAX_CONTENT_LENGTH` in `app.py`).

### HTTP API
Upload and get JSON response by setting `Accept: application/json` or `?json=1`.

Example (PowerShell):
```powershell
$Url = "http://127.0.0.1:5000/upload"
Invoke-RestMethod -Method Post -Uri $Url -Headers @{ Accept = 'application/json' } -Form @{ file = Get-Item .\img\03.jpeg }
```

Example (curl):
```bash
curl -s -X POST \
  -H "Accept: application/json" \
  -F "file=@img/03.jpeg" \
  http://127.0.0.1:5000/upload | jq
```

Sample JSON response shape:
```json
{
  "message": "Uploaded successfully",
  "filename": "20250101_123045_abcdef123456.jpeg",
  "path": "images/20250101_123045_abcdef123456.jpeg",
  "saved_at": "2025-01-01T12:30:45.123456Z",
  "original_filename": "03.jpeg",
  "content_type": "image/jpeg",
  "ocr_text": "...",
  "medicines": [
    { "name": "Paracetamol", "confidence": 0.92 },
    { "name": "Ibuprofen",   "confidence": 0.73 }
  ]
}
```

---

## How it works
- `file_storage.py`: validates extension, generates a timestamped unique filename, saves under `images/`.
- `ocr_service.py`: loads a docTR OCR predictor and extracts text from the uploaded image.
- `llm.py`: calls an OpenAI-compatible endpoint (default OpenRouter) to parse medicine candidates from OCR text.
- `app.py`: Flask routes; renders HTML or returns JSON.

Default OCR models (good for handwriting):
- Detection: `db_resnet50`
- Recognition: `sar_resnet31`

You can swap recognition to e.g. `vitstr_small` if it fits your data better.

---

## Project structure
```
.
├─ app.py
├─ file_storage.py
├─ llm.py
├─ ocr_service.py
├─ templates/
│  ├─ upload.html
│  └─ result.html
├─ images/          # uploaded files (ignored by Git)
├─ img/             # sample/test images (ignored by Git)
├─ env.example
├─ requirements.txt
├─ .gitignore
└─ venv/
```

Note: `images/` and `img/` are ignored by Git (configured in `.gitignore`). If you previously committed files there, run:
```bash
git rm -r --cached images img
git commit -m "chore: ignore uploaded and test images"
```

---

## Configuration
- Max upload size: change `app.config["MAX_CONTENT_LENGTH"]` in `app.py` (default 16 MB).
- Allowed file types: edit `ALLOWED_EXTENSIONS` in `file_storage.py`.
- API model: change the `model` default in `llm.py` (`extract_medicine_candidates`).
- LLM provider: set `OPENROUTER_API_KEY` + `OPENROUTER_BASE_URL`, or use `OPENAI_API_KEY` with a compatible base URL.

---

## Troubleshooting
- Slow first run: docTR downloads model weights; allow time and network access.
- Torch/torchvision mismatch: pin compatible versions or upgrade both together.
- PDF OCR errors: install `pypdfium2` and `weasyprint`.
- Empty `medicines`: verify `OPENROUTER_API_KEY` (or compatible key) is set and the model name is valid.
- Handwriting quality: try different recognition backbones (e.g., `vitstr_small`), or improve image quality (lighting, resolution, crop).

---

## Security notes
- Uploaded files are saved under `images/` and served back. The folder is ignored by Git but still present on disk; purge periodically if needed.
- Do not commit real API keys. Use `.env`/`env` files and keep them out of version control.

---

