import io
import os

import requests
from PIL import Image, ImageOps


def to_small_jpeg(source, max_bytes=950_000):
    """OCR.space 무료 한도(1MB)에 맞게 사진 줄이기. 파일 경로나 파일 객체를 받음"""
    img = ImageOps.exif_transpose(Image.open(source)).convert("RGB")
    data = b""
    for size in (1600, 1200, 900):
        resized = img.copy()
        resized.thumbnail((size, size))
        for quality in (85, 70, 55):
            buf = io.BytesIO()
            resized.save(buf, "JPEG", quality=quality)
            data = buf.getvalue()
            if len(data) <= max_bytes:
                return data
    return data


def read_text(img_bytes):
    """사진에서 글자 읽기"""
    r = requests.post(
        "https://api.ocr.space/parse/image",
        files={"file": ("label.jpg", img_bytes, "image/jpeg")},
        data={
            "apikey": os.environ["OCR_SPACE_API_KEY"],
            "language": "eng",
            "OCREngine": "2",
        },
        timeout=30,
    )
    r.raise_for_status()
    data = r.json()
    if data.get("IsErroredOnProcessing"):
        raise RuntimeError(str(data.get("ErrorMessage")))
    results = data.get("ParsedResults") or []
    return results[0].get("ParsedText", "") if results else ""