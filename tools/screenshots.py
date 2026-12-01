"""Рендер сохранённого вывода консольных программ в PNG-«скриншоты»."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

from gfx import font, mono, text_size

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "runs"
ASSETS = ROOT / "report" / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)

BG = (12, 12, 12)
TITLE_BG = (42, 42, 46)
TEXT = (222, 222, 218)
ACCENT = (120, 200, 255)
LINE_H = 31
FONT_SIZE = 22
PAD = 26
MAX_COLS = 118


def load_lines(path: Path, width_cols: int = MAX_COLS) -> list[str]:
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.rstrip()
        while len(line) > width_cols:
            out.append(line[:width_cols])
            line = "  " + line[width_cols:]
        out.append(line)
    return out


def render(path_in: Path, path_out: Path, title: str, wrap_cols: int = MAX_COLS,
           max_lines: int | None = None):
    lines = load_lines(path_in, wrap_cols)
    if max_lines:
        lines = lines[:max_lines]

    f = mono(FONT_SIZE)
    probe = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    char_w = probe.textlength("M", font=f)
    cols = max(len(l) for l in lines) if lines else 40
    cols = min(max(cols, 60), wrap_cols)
    width = int(cols * char_w) + 2 * PAD + 24
    title_h = 46
    height = title_h + len(lines) * LINE_H + 2 * PAD

    img = Image.new("RGB", (width, height), BG)
    d = ImageDraw.Draw(img)

    # заголовок окна
    d.rectangle((0, 0, width, title_h), fill=TITLE_BG)
    d.rectangle((0, title_h - 2, width, title_h), fill=(70, 70, 76))
    d.text((PAD, title_h / 2), title, font=font(20), fill=(210, 210, 215), anchor="lm")
    for i, col in enumerate(((235, 95, 85), (240, 190, 70), (110, 200, 110))):
        cx = width - PAD - 18 - i * 30
        d.ellipse((cx - 8, title_h / 2 - 8, cx + 8, title_h / 2 + 8), fill=col)

    y = title_h + PAD
    for line in lines:
        color = TEXT
        if line.startswith("  +---") or line.startswith("  |"):
            color = (190, 210, 235)
        if "ИТОГО" in line or "Итог:" in line or "ускорение =" in line:
            color = (255, 232, 140)
        if line.startswith("====") or line.startswith("---"):
            color = ACCENT
        d.text((PAD, y), line, font=f, fill=color)
        y += LINE_H

    img.save(str(path_out), format="PNG", dpi=(160, 160))
    print("saved", path_out, img.size)


def inject_inputs(text: str, values: tuple[str, str, str]) -> str:
    a, b, c = values
    text = text.replace("Введите количество разбиений n: ", f"Введите количество разбиений n: {a}\n")
    text = text.replace("Введите количество потоков для основного вычисления: ",
                        f"Введите количество потоков для основного вычисления: {b}\n")
    text = text.replace("Введите максимальное количество потоков для тестирования: ",
                        f"Введите максимальное количество потоков для тестирования: {c}\n")
    return text


def main():
    lab1 = RUNS / "lab1"
    lab2 = RUNS / "lab2"
    vals = ("50000000", "8", "16")

    for key, title in (("pthread", "lab1_pthread.exe  —  POSIX threads"),
                       ("stdthread", "lab1_stdthread.exe  —  std::thread"),
                       ("omp", "lab1_omp.exe  —  OpenMP")):
        src = lab1 / f"lab1_{key}_c1_out.txt"
        tmp = ASSETS / f"_tmp_{key}.txt"
        tmp.write_text(inject_inputs(src.read_text(encoding="utf-8"), vals), encoding="utf-8")
        render(tmp, ASSETS / f"shot_lab1_{key}.png",
               f"C:\\parallel_labs\\lab1\\build\\lab1_{key}.exe")
        tmp.unlink()

    for src, out, title in (
            ("s1_pthread.txt", "shot_lab2_s1.png", "lab2_pthread.exe --tasks tasks_s1.txt --read-delay 40 --compute-delay 20 --write-delay 10"),
            ("s2_pthread.txt", "shot_lab2_s2.png", "lab2_pthread.exe --tasks tasks_s2.txt --read-delay 10 --compute-delay 5"),
            ("s3_pthread_buf.txt", "shot_lab2_s3_buf.png", "lab2_pthread.exe --tasks tasks_s3.txt --write-delay 8 --buffered"),
            ("s3_pthread_unbuf.txt", "shot_lab2_s3_unbuf.png", "lab2_pthread.exe --tasks tasks_s3.txt --write-delay 8 --unbuffered"),
            ("s1_omp.txt", "shot_lab3_lab2_omp.png", "lab2_omp.exe --tasks tasks_s1.txt --threads 10  (OpenMP)"),
            ("s3_omp_unbuf.txt", "shot_lab3_lab2_omp_s3.png", "lab2_omp.exe --tasks tasks_s3.txt --unbuffered --threads 6")):
        render(lab2 / src, ASSETS / out, title)


if __name__ == "__main__":
    main()
