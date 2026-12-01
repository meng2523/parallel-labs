"""Дополнительные рисунки: формула варианта и структуры данных ЛР2."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

from gfx import arrow, dashed_line, font, rounded

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "report" / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)

FG = (25, 25, 35)


def formula():
    img = Image.new("RGB", (1500, 300), "white")
    d = ImageDraw.Draw(img)
    f, fs, f2 = font(58), font(36), font(38)
    y = 140
    x = 40
    d.text((x, y), "f(x) =", font=f, fill=FG, anchor="lm")
    x += d.textlength("f(x) = ", font=f)
    d.text((x, y), "√x", font=f, fill=FG, anchor="lm")
    x += d.textlength("√x", font=f) + 8
    d.text((x, y), "· e", font=f, fill=FG, anchor="lm")
    x += d.textlength("· e", font=f)
    d.text((x, y - 36), "−x/2", font=fs, fill=FG, anchor="lm")
    x += d.textlength("−x/2", font=fs) + 34

    d.text((x, y), "отрезок [2; 10]", font=f2, fill=FG, anchor="lm")
    x += d.textlength("отрезок [2; 10]", font=f2) + 44

    d.text((x, y), "ε = 10", font=f2, fill=FG, anchor="lm")
    x += d.textlength("ε = 10", font=f2)
    d.text((x, y - 26), "−2", font=font(28), fill=FG, anchor="lm")
    x += d.textlength("−2", font=font(28)) + 10
    d.text((x, y), "; 10", font=f2, fill=FG, anchor="lm")
    x += d.textlength("; 10", font=f2)
    d.text((x, y - 26), "−3", font=font(28), fill=FG, anchor="lm")
    x += d.textlength("−3", font=font(28)) + 40

    img.crop((0, 74, int(x), 206)).save(str(ASSETS / "fig_formula.png"),
                                        format="PNG", dpi=(200, 200))
    print("saved fig_formula.png")


def struct_lab2():
    W, H = 1560, 980
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)

    def box(x, y, w, h, title, body, fill, edge, fsize=22):
        rounded(d, (x, y, x + w, y + h), 14, fill, edge, 3)
        d.text((x + w / 2, y + 28), title, font=font(24, True), fill=FG, anchor="mm")
        d.multiline_text((x + 20, y + 52), body, font=font(fsize), fill=(40, 40, 55))

    # --- верхний ряд
    box(30, 40, 330, 190, "Менеджер",
        "(главный поток)\nсоздаёт исполнителей,\nожидает pthread_join",
        (226, 238, 255), (50, 80, 150))
    box(410, 40, 330, 150, "Job",
        "int id;\nunsigned long long value;", (255, 248, 226), (150, 120, 30))
    box(790, 40, 330, 190, "Исполнитель",
        "(отдельный поток)\nчтение → разложение\n→ буфер → файл → журнал",
        (226, 246, 232), (40, 120, 70))
    box(1170, 40, 360, 190, "Файл исполнителя",
        "result_XX.txt\nсоздаёт только\nсвой поток", (238, 238, 242), (90, 90, 100))

    # --- нижний ряд
    box(30, 380, 420, 300, "Result",
        "int id;\nunsigned long long value;\nvector<unsigned long long>\n    factors;\ndouble t_read, t_compute,\n    t_write, t_total;\nbool ok;",
        (255, 248, 226), (150, 120, 30), fsize=21)
    box(500, 380, 470, 300, "Общие данные",
        "pthread_mutex_t g_mutex;\npthread_cond_t g_cond;\nint g_done, g_total;\ndouble g_t0;\nFILE* g_log;",
        (255, 236, 236), (160, 60, 60), fsize=21)
    box(1020, 380, 510, 300, "Наблюдатель",
        "(отдельный поток)\nwhile (g_done < g_total)\n    pthread_cond_wait(...);\nвывод «k из M»",
        (232, 242, 250), (60, 100, 150), fsize=21)

    # --- связи
    arrow(d, (360, 135), (406, 135), (60, 60, 70), 3)
    d.text((360, 108), "создаёт", font=font(20), fill=(90, 90, 100))
    arrow(d, (740, 135), (786, 135), (60, 60, 70), 3)
    d.text((742, 108), "arg", font=font(20), fill=(90, 90, 100))
    arrow(d, (1120, 135), (1166, 135), (60, 60, 70), 3)
    d.text((1122, 108), "fwrite", font=font(20), fill=(90, 90, 100))

    arrow(d, (250, 230), (250, 376), (60, 60, 70), 3)
    d.text((262, 300), "Params: задержки, режим\nбуферизации (только чтение)",
           font=font(19), fill=(90, 90, 100))

    # возврат результата: вниз, влево, вниз
    d.line([(950, 230), (950, 330)], fill=(60, 60, 70), width=3)
    d.line([(950, 330), (240, 330)], fill=(60, 60, 70), width=3)
    arrow(d, (240, 330), (240, 376), (60, 60, 70), 3)
    d.text((470, 300), "return Result (менеджер получает его из pthread_join)",
           font=font(19), fill=(90, 90, 100))

    # пунктир: общие данные <-> наблюдатель
    dashed_line(d, (974, 530), (1016, 530), (60, 100, 150), 3, 10, 6)
    d.text((988, 500), "cond_wait / signal", font=font(19), fill=(60, 100, 150))

    # пунктир: исполнитель -> общие данные (через журнал)
    dashed_line(d, (1100, 230), (1100, 300), (150, 60, 60), 2, 10, 7)
    d.line([(1100, 300), (860, 300)], fill=(150, 60, 60), width=2)
    d.line([(860, 300), (860, 376)], fill=(150, 60, 60), width=2)
    d.text((880, 272), "log_msg(): lock / unlock", font=font(19), fill=(150, 60, 60))

    img.save(str(ASSETS / "fig_struct_lab2.png"), format="PNG", dpi=(200, 200))
    print("saved fig_struct_lab2.png")


if __name__ == "__main__":
    formula()
    struct_lab2()
