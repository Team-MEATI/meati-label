import re
from difflib import SequenceMatcher

# 라벨에서 찾을 부위명. 못 찾는 부위가 나오면 여기에 추가
CUTS = [
    "Scotch Fillet", "Rib Eye", "Ribeye", "Eye Fillet", "Tenderloin",
    "Porterhouse", "Sirloin", "New York", "T-Bone", "Rump", "Rump Cap",
    "Flat Iron", "Oyster Blade", "Blade", "Chuck", "Brisket", "Flank",
    "Skirt", "Topside", "Silverside", "Round", "Shin", "Gravy Beef",
    "Osso Bucco", "Short Ribs", "Cheek", "Mince",
]


def normalize(text):
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def find_cut(text):
    norm = normalize(text)
    # 긴 이름부터 찾아야 "Rump Cap"이 "Rump"로 잡히지 않음
    for cut in sorted(CUTS, key=len, reverse=True):
        if f" {normalize(cut)} " in f" {norm} ":
            return cut

    # OCR 오타 허용 (예: Sirloia → Sirloin). 짧은 이름은 잘못 잡힐 수 있어 제외
    words = norm.split()
    best, best_score = None, 0.84
    for cut in CUTS:
        target = normalize(cut)
        if len(target) < 7:
            continue
        n = len(target.split())
        for i in range(len(words) - n + 1):
            score = SequenceMatcher(None, target, " ".join(words[i:i + n])).ratio()
            if score > best_score:
                best, best_score = cut, score
    return best


def find_feeding(text):
    norm = f" {normalize(text)} "
    if re.search(r" grass ?fed ", norm):
        return "Grass Fed"
    if re.search(r" grain ?fed ", norm):
        return "Grain Fed"
    return None


def find_numbers(text):
    """무게(g), 총 가격, kg당 가격 찾기"""
    # 0.668처럼 소수 셋째 자리는 무게(kg), 22.04처럼 둘째 자리는 금액. 12.02.24 같은 날짜는 제외
    weights = [float(x) for x in re.findall(r"(?<![\d.])(\d{1,2}\.\d{3})(?![\d.])", text)]
    moneys = [float(x) for x in re.findall(r"(?<![\d.])(\d{1,3}\.\d{2})(?![\d.])", text)]

    # 무게 × kg당 가격 = 총 가격이 맞는 조합이면 확실함
    for w in weights:
        for per_kg in moneys:
            for total in moneys:
                if total > 0 and abs(w * per_kg - total) <= 0.02:
                    return round(w * 1000), total, per_kg

    # 조합을 못 찾으면 글자를 보고 하나씩 찾기
    weight_g = None
    m = re.search(r"(?<![\$\d.])(\d+(?:\.\d+)?)\s*(kg|g)\b", text, re.I)
    if m:
        value = float(m.group(1))
        weight_g = round(value * 1000 if m.group(2).lower() == "kg" else value)
    elif weights:
        weight_g = round(weights[0] * 1000)

    m = re.search(r"\$\s*(\d+\.\d{2})\s*(?:/|per)\s*kg", text, re.I)
    per_kg = float(m.group(1)) if m else None

    m = re.search(r"total[^$]{0,20}\$\s*(\d+\.\d{2})", text, re.I) or re.search(
        r"\$\s*(\d+\.\d{2})(?!\d|\s*(?:/|per))", text, re.I
    )
    total = float(m.group(1)) if m else None
    return weight_g, total, per_kg


def parse_label(text):
    weight_g, total, per_kg = find_numbers(text)
    return {
        "cut_name_en": find_cut(text),
        "feeding": find_feeding(text),
        "weight_g": weight_g,
        "price_aud": total,
        "price_per_kg_aud": per_kg,
    }