import csv
import os
import time

from dotenv import load_dotenv

from label_parser import parse_label
from ocr import read_text, to_small_jpeg

load_dotenv()
SAMPLES = "samples"


def same(a, b):
    return (a or "").strip().lower() == (b or "").strip().lower()


def main():
    with open(os.path.join(SAMPLES, "answers.csv"), encoding="utf-8-sig") as f:
        answers = list(csv.DictReader(f))

    cut_score = feed_score = 0
    for ans in answers:
        print(f"\n--- {ans['file']} ---")
        try:
            text = read_text(to_small_jpeg(os.path.join(SAMPLES, ans["file"])))
        except Exception as e:
            print("에러:", e)
            continue

        out = parse_label(text)
        cut_ok = same(out["cut_name_en"], ans["cut_name_en"])
        feed_ok = same(out["feeding"], ans["feeding"])
        cut_score += cut_ok
        feed_score += feed_ok

        print("읽은 글자:", " / ".join(text.split("\n")))
        print("결과:", out)
        print(f"부위 {'O' if cut_ok else 'X'}, 사육 {'O' if feed_ok else 'X'}")
        time.sleep(1)

    print(f"\n===== 부위 {cut_score}/{len(answers)}, 사육 {feed_score}/{len(answers)} =====")


if __name__ == "__main__":
    main()
    