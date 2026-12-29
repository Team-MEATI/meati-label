# meati-label

호주 마트의 소고기 라벨 사진을 읽어 부위명, 사육 방식, 중량, 가격을 JSON으로 돌려주는 **MEATI의 라벨 인식 서버**입니다.

> 🚧 개발 중: 인식 방식을 비교 테스트하고 있습니다.

## 역할

```
앱 → meati-server (NestJS) → meati-label (FastAPI) → OCR / LLM
```

- 앱은 이 서버를 직접 호출하지 않고, 항상 meati-server를 거칩니다.
- 이 서버는 라벨에 적힌 글자를 읽는 일만 합니다.
- 한국 부위명 매핑, 레시피 추천, 스캔 기록 저장은 meati-server가 담당합니다.

## 인식 방식

모델을 직접 학습시키지 않고 기존 OCR과 LLM을 사용합니다. 실제 라벨 사진으로 두 방식을 비교한 뒤 하나로 정합니다.

| 방식 | 흐름 |
|---|---|
| A. OCR + LLM | OCR.space로 글자 추출 → Gemini가 JSON으로 정리 |
| B. LLM 비전 | Gemini에 사진을 바로 전달 |

## 응답 형식 (초안)

```json
{
  "success": true,
  "cut_name_en": "Scotch Fillet",
  "feeding": "Grass Fed",
  "msa_grade": null,
  "weight_g": 350,
  "price_aud": 18.5,
  "price_per_kg_aud": 52.86,
  "raw_text": "SCOTCH FILLET STEAK GRASS FED ...",
  "confidence": 0.92
}
```

라벨에서 읽지 못한 값은 `null`입니다. `success`가 `false`면 앱에서 부위 직접 검색 화면으로 이동합니다.

## 실행 방법

Python 3.10 이상이 필요합니다.

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

프로젝트 폴더에 `.env` 파일을 만들고 아래 값을 채웁니다. `.env`는 커밋하지 않습니다.

```
GEMINI_API_KEY=
OCR_SPACE_API_KEY=
GEMINI_MODEL=gemini-3.5-flash-lite
```

## 인식 방식 비교 테스트

1. `samples/`에 라벨 사진을 넣습니다.
2. `samples/answers.csv`에 사진별 정답을 적습니다.

   ```
   file,cut_name_en,feeding
   01.jpg,Scotch Fillet,Grass Fed
   ```

3. `python compare.py`를 실행합니다.

방식별 정답 수가 터미널에 출력되고, 자세한 결과는 `results.json`에 저장됩니다.

## 관련 레포

- [meati-server](https://github.com/Team-MEATI/meati-server): 메인 백엔드 (NestJS)
- [meati-app](https://github.com/Team-MEATI/meati-app): 앱 (React Native)