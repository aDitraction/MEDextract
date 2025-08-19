import os
import re
import json
from typing import List, Dict, Any

from openai import OpenAI
from dotenv import load_dotenv

# Load from default .env and also from a file named 'env' in the project root
load_dotenv()
load_dotenv("env")


BASE_URL = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")
API_KEY = (
    os.getenv("OPENROUTER_API_KEY")
    or os.getenv("OPENAI_API_KEY")
    or os.getenv("OPENROUTER_KEY")
)

client = OpenAI(base_url=BASE_URL, api_key=API_KEY)


PROMPT_TEMPLATE = (
    "Extract all possible medicine names from the following OCR text and rank them by confidence.\n"
    "Return only a JSON array (no extra text).\n"
    "Each array element must contain the keys 'name' and 'confidence' (0-1 float).\n\n"
    "OCR_TEXT: \"{ocr_text}\""
)


def _build_prompt(ocr_text: str) -> str:
    return PROMPT_TEMPLATE.format(ocr_text=ocr_text)


def _parse_json_array(text: str) -> List[Dict[str, Any]]:
    match = re.search(r"\[.*\]", text, flags=re.DOTALL)
    candidate = match.group(0) if match else text
    try:
        data = json.loads(candidate)
        if isinstance(data, list):
            normalized: List[Dict[str, Any]] = []
            for item in data:
                if not isinstance(item, dict):
                    continue
                name = str(item.get("name", "")).strip()
                try:
                    confidence = float(item.get("confidence", 0))
                except (TypeError, ValueError):
                    confidence = 0.0
                if name:
                    normalized.append({"name": name, "confidence": confidence})
            return normalized
    except json.JSONDecodeError:
        pass
    return []


def extract_medicine_candidates(ocr_text: str, *, model: str = "openai/gpt-oss-20b:free") -> List[Dict[str, Any]]:
    if not API_KEY:
        return []
    prompt = _build_prompt(ocr_text)
    completion = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
    )
    content = completion.choices[0].message.content or "[]"
    return _parse_json_array(content)


if __name__ == "__main__":
    sample_text = "Paracetamol 500mg, Amoxicillin, Ibuprofen 200 mg"
    results = extract_medicine_candidates(sample_text)
    print(json.dumps(results, ensure_ascii=False, indent=2))