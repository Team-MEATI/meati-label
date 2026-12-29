import io
import logging
import os
import secrets

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, File, Header, HTTPException, UploadFile

from label_parser import parse_label
from ocr import read_text, to_small_jpeg

load_dotenv()
logger = logging.getLogger("uvicorn.error")
MAX_UPLOAD_BYTES = 10 * 1024 * 1024  # 10MB

app = FastAPI(title="MEATI 라벨 인식 서버")


def check_key(x_internal_key: str = Header(default="")):
    """meati-server만 부를 수 있게 비밀 키 확인"""
    expected = os.environ["INTERNAL_KEY"]
    if not secrets.compare_digest(x_internal_key.encode(), expected.encode()):
        raise HTTPException(401, "잘못된 내부 키입니다")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/recognize", dependencies=[Depends(check_key)])
def recognize(image: UploadFile = File(...)):
    raw = image.file.read(MAX_UPLOAD_BYTES + 1)
    if len(raw) > MAX_UPLOAD_BYTES:
        raise HTTPException(413, "사진은 10MB 이하만 가능합니다")

    try:
        small = to_small_jpeg(io.BytesIO(raw))
    except Exception:
        raise HTTPException(400, "사진 파일이 아닙니다")

    try:
        text = read_text(small)
    except Exception:
        logger.exception("OCR 호출 실패")
        raise HTTPException(502, "글자 인식 서비스에 연결하지 못했습니다")

    result = parse_label(text)
    reason = None
    if not text.strip():
        reason = "no_text"  # 글자를 하나도 못 읽음 → 다시 찍기
    elif result["cut_name_en"] is None:
        reason = "no_cut_name"  # 글자는 읽었지만 부위명이 없음 → 직접 입력

    return {"success": reason is None, "reason": reason, **result, "raw_text": text}