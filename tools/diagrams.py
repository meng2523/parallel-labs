"""Схемы для отчёта: диаграммы деятельности (ЛР1, ЛР2) и диаграммы
последовательности (ЛР2, три типовые ситуации).  Pillow, без внешних
библиотек и без Graphviz."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

from gfx import (arrow, boxed_text, dashed_line, diamond, end_node, font,
                 rounded, start_node, text_size, wrap)

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "report" / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)

FG = (25, 25, 35)
BOX_FILL = (233, 241, 255)
BOX_EDGE = (42, 72, 140)
DEC_FILL = (255, 244, 219)
DEC_EDGE = (160, 116, 26)
LOOP_FILL = (237, 232, 250)
LOOP_EDGE = (95, 70, 160)
GRAY = (60, 60, 70)
LGRAY = (95, 95, 105)


class Flow:
    """Вертикальная блок-схема с автоматической раскладкой."""

    def __init__(self, width=1200, top=70, gap=60):
        self.W = width
        self.y = top
        self.gap = gap
        self.nodes = []
        self.img = Image.new("RGB", (width, 4200), "white")
        self.d = ImageDraw.Draw(self.img)

    # ------------------------------------------------------------- узлы
    def start(self):
        r = 24
        start_node(self.d, (self.W // 2, self.y + r))
        self.nodes.append(dict(kind="start", cy=self.y + r, half=r, cx=self.W // 2))
        self.y += 2 * r + self.gap

    def end(self):
        r = 28
        end_node(self.d, (self.W // 2, self.y + r))
        self.nodes.append(dict(kind="end", cy=self.y + r, half=r, cx=self.W // 2))
        self.y += 2 * r + self.gap

    def node(self, text, kind="box", w=820, cx=None, font_size=26, line_h=34):
        cx = cx if cx is not None else self.W // 2
        f = font(font_size)
        lines = wrap(self.d, text, f, w - 50)
        th = len(lines) * line_h
        h = th + (58 if kind == "diamond" else 34)
        if kind == "diamond":
            diamond(self.d, (cx, self.y + h / 2), w, h, "\n".join(lines), f, DEC_FILL, DEC_EDGE)
        elif kind == "loop":
            rounded(self.d, (cx - w / 2, self.y, cx + w / 2, self.y + h), 26,
                    LOOP_FILL, LOOP_EDGE, 3)
            self.d.text((cx, self.y + h / 2), "\n".join(lines), font=f, fill=FG,
                        align="center", anchor="mm")
        else:
            rounded(self.d, (cx - w / 2, self.y, cx + w / 2, self.y + h), 16,
                    BOX_FILL, BOX_EDGE, 3)
            self.d.text((cx, self.y + h / 2), "\n".join(lines), font=f, fill=FG,
                        align="center", anchor="mm")
        node = dict(kind=kind, cy=self.y + h / 2, top=self.y, h=h, cx=cx, w=w)
        self.nodes.append(node)
        self.y += h + self.gap
        return node

    def group(self, text, top, bottom, cx=600, w=900):
        dashed_line(self.d, (cx - w / 2, top), (cx + w / 2, top), (150, 150, 160), 2)
        dashed_line(self.d, (cx - w / 2, bottom), (cx + w / 2, bottom), (150, 150, 160), 2)
        dashed_line(self.d, (cx - w / 2, top), (cx - w / 2, bottom), (150, 150, 160), 2)
        dashed_line(self.d, (cx + w / 2, top), (cx + w / 2, bottom), (150, 150, 160), 2)
        self.d.text((cx - w / 2 + 4, top - 32), text, font=font(22), fill=(80, 80, 95))

    def arrows(self):
        for a, b in zip(self.nodes, self.nodes[1:]):
            y0 = a["top"] + a["h"] if "h" in a else a["cy"] + a["half"]
            y1 = b["top"] if "h" in b else b["cy"] - b["half"]
            arrow(self.d, (a["cx"], y0), (b["cx"], y1), GRAY, 3)

    def label_between(self, a, b, text, dx=16):
        y0 = a["top"] + a["h"] if "h" in a else a["cy"] + a["half"]
        y1 = b["top"] if "h" in b else b["cy"] - b["half"]
        self.d.text((a["cx"] + dx, (y0 + y1) / 2), text, font=font(22), fill=LGRAY, anchor="lm")

    def loop_back(self, frm, to, channel_x=95, label="да"):
        y0 = frm["top"] + frm["h"]
        y_mid = y0 + 30
        y1 = to["top"] + 24
        self.d.line([(frm["cx"], y0), (frm["cx"], y_mid)], fill=GRAY, width=3)
        self.d.line([(frm["cx"], y_mid), (channel_x, y_mid)], fill=GRAY, width=3)
        self.d.line([(channel_x, y_mid), (channel_x, y1)], fill=GRAY, width=3)
        arrow(self.d, (channel_x, y1), (to["cx"] - to["w"] / 2, y1), GRAY, 3)
        self.d.text((channel_x + 16, y_mid + 12), label, font=font(22), fill=LGRAY)

    def save(self, name):
        h = min(int(self.y + 10), self.img.size[1])
        self.img.crop((0, 0, self.W, h)).save(str(ASSETS / name), format="PNG", dpi=(200, 200))
        print("saved", ASSETS / name)


# ---------------------------------------------------------------- ЛР1
def activity_lab1():
    fl = Flow(width=1200)
    fl.start()
    fl.node("Ввод: n — число разбиений, T — потоков для расчёта, "
            "Tmax — максимум потоков для теста", w=900)
    fl.node("h = (b − a)/n;  эталонное значение I* = 1.3882724299", w=900)
    nd = fl.node("Параметры корректны (n > 0, 1 ≤ T ≤ n, Tmax ≥ 1)?",
                 kind="diamond", w=880)
    n3 = fl.node("Однопоточный расчёт: I1 и t1 — базовое время для ускорения", w=900)
    fl.node("Цикл p = 1 ... Tmax", kind="loop", w=420)
    n5 = fl.node("Создать p потоков; потоку k выделить диапазон "
                 "[ n*k/p , n*(k+1)/p ) из n прямоугольников", w=900)
    fl.node("Поток k: s(k) = Σ f(a + i*h) по своему диапазону "
            "(общих переменных и блокировок нет)", w=900)
    fl.node("Главный поток: pthread_join (std::thread — join); I = h * Σ s(k)", w=900)
    fl.node("tp; ускорение S = t1/tp; эффективность E = S/p * 100 %; "
            "вывод строки таблицы", w=900)
    nd2 = fl.node("p < Tmax ?", kind="diamond", w=320)
    fl.node("Вывод сводной таблицы; сравнение «1 поток» и «T потоков»", w=900)
    fl.node("Точность: для eps = 10^-2 и eps = 10^-3 удваивать n, пока "
            "|I(2n) − I(n)| ≥ eps; уточнение по Рунге I ≈ I(2n) + (I(2n) − I(n))", w=940)
    fl.end()

    fl.arrows()
    fl.label_between(nd, n3, "да")
    fl.label_between(nd2, fl.nodes[-3], "нет")
    fl.loop_back(nd2, n5, channel_x=95, label="да")

    # ветка ошибки: из правой вершины ромба вниз к блоку сообщения
    d = fl.d
    ex = 1070
    d.line([(nd["cx"] + nd["w"] / 2, nd["cy"]), (ex, nd["cy"])], fill=GRAY, width=3)
    arrow(d, (ex, nd["cy"]), (ex, nd["cy"] + 56), GRAY, 3)
    d.text((ex - 120, nd["cy"] - 26), "нет", font=font(22), fill=LGRAY)
    b = boxed_text(d, (ex, nd["cy"] + 120), "Сообщение\nоб ошибке", font(24), pad_x=14,
                   pad_y=12, fill=(255, 235, 235), outline=(170, 60, 60))
    arrow(d, (ex, b[3]), (ex, b[3] + 60), GRAY, 3)
    end_node(d, (ex, b[3] + 90), r=24)
    fl.save("fig_activity_lab1.png")


# ---------------------------------------------------------------- ЛР2
def activity_lab2():
    fl = Flow(width=1200, top=110)
    fl.start()
    a1 = fl.node("Менеджер: прочитать файл заданий — список чисел N(1) … N(M)", w=900)
    a2 = fl.node("Создать каталог результатов, открыть общий журнал, "
                 "обнулить счётчик завершённых задач (0 из M)", w=900)
    a3 = fl.node("Запустить поток-наблюдатель: ожидание на условной переменной",
                 kind="loop", w=580)
    a4 = fl.node("Цикл по задачам i = 1 … M", kind="loop", w=440)
    a5 = fl.node("Создать поток-исполнитель для задачи i; передать N(i), "
                 "номер задачи и параметры задержек", w=900)

    top = fl.y + 44
    fl.y = top
    w1 = fl.node("1. Имитация задержки чтения исходных данных", w=780)
    w2 = fl.node("2. Разложение N(i) на простые множители (пробные делители)", w=780)
    w3 = fl.node("3. Накопление результата в буфере (vector<unsigned long long>)",
                 w=780)
    w4 = fl.node("4. Запись в СВОЙ файл result_XX.txt: одной порцией (буфер) "
                 "или по одной записи", w=780)
    w5 = fl.node("5. Критическая секция: ++завершено, signal(cond), строка в журнал",
                 w=780)
    bottom = fl.y - fl.gap + 10
    fl.group("Исполнитель i — отдельный поток, отдельный файл результатов",
             top - 6, bottom, cx=600, w=900)
    a6 = fl.node("Менеджер: pthread_join каждого потока, сбор Result "
                 "(множители, времена этапов)", w=900)
    a7 = fl.node("Наблюдатель: вывод «завершено k из M» при каждом сигнале", w=900)
    a8 = fl.node("Последовательный прогон тех же задач — базовая линия t_посл", w=900)
    a9 = fl.node("Вывод таблицы задач, ускорения S = t_посл/t_пар, "
                 "эффективности E = S/M * 100 %", w=900)
    a10 = fl.node("Проверка: для каждой задачи создан свой файл результатов", w=900)
    fl.end()

    fl.arrows()
    fl.loop_back(a6, a4, channel_x=70, label="i < M")
    fl.save("fig_activity_lab2.png")


# -------------------------------------------------- диаграммы последовательности
class Seq:
    ROW = 76

    def __init__(self, title, actors, width=1800, top=250, row=76):
        self.title = title
        self.actors = actors
        self.W = width
        self.top = top
        self.row = 0
        self.ops = []
        self.frames = []
        self.pad = 30
        self.step = (width - 2 * self.pad) / len(actors)
        h = top + 4000
        self.img = Image.new("RGB", (width, h), "white")
        self.d = ImageDraw.Draw(self.img)

    def _x(self, name):
        return self.pad + (self.actors.index(name) + 0.5) * self.step

    # --------------------------------------------------------- операции
    def msg(self, a, b, text, dashed=False, ret=False):
        self.ops.append(dict(kind="msg", a=a, b=b, text=text, dashed=dashed,
                             ret=ret, row=self.row))
        self.row += 1

    def self_msg(self, a, text):
        self.ops.append(dict(kind="self", a=a, text=text, row=self.row))
        self.row += 1

    def note(self, a, text):
        self.ops.append(dict(kind="note", a=a, text=text, row=self.row))
        self.row += 1

    def gap(self, n=1):
        self.row += n

    def frame(self, label, r0, r1, cond=""):
        self.frames.append(dict(label=label, cond=cond, r0=r0, r1=max(r0, r1 - 1)))

    # --------------------------------------------------------- отрисовка
    def render(self):
        d = self.d
        h = self.top + self.row * self.ROW + 110
        img = Image.new("RGB", (self.W, h), "white")
        d = ImageDraw.Draw(img)
        self.d = d
        d.text((self.W // 2, 50), self.title, font=font(34, True), fill=FG, anchor="mm")

        for name in self.actors:
            x = self._x(name)
            f = font(24, True)
            lines = name.split("\n")
            tw = max(d.textlength(t, font=f) for t in lines)
            th = len(lines) * 32
            bw, bh = tw + 46, th + 26
            rounded(d, (x - bw / 2, 100, x + bw / 2, 100 + bh), 12,
                    (236, 240, 250), (60, 80, 140), 3)
            d.multiline_text((x, 100 + bh / 2), name, font=f, fill=FG, anchor="mm",
                             align="center")
            dashed_line(d, (x, 100 + bh), (x, h - 40), (150, 150, 165), 2, dash=8, gap=8)

        for fr in self.frames:
            y0 = self.top + fr["r0"] * self.ROW - 34
            y1 = self.top + fr["r1"] * self.ROW + 12
            d.rectangle((60, y0, self.W - 30, y1), outline=(120, 120, 140), width=2)
            tab_w = 110
            d.polygon([(60, y0), (60 + tab_w, y0), (60 + tab_w - 16, y0 + 34), (60, y0 + 34)],
                      fill=(232, 232, 240), outline=(120, 120, 140))
            d.text((70, y0 + 17), fr["label"], font=font(22, True), fill=(60, 60, 80),
                   anchor="lm")
            if fr["cond"]:
                d.text((60 + tab_w + 20, y0 + 17), fr["cond"], font=font(22),
                       fill=(70, 70, 90), anchor="lm")

        for op in self.ops:
            y = self.top + op["row"] * self.ROW
            if op["kind"] == "msg":
                self._draw_msg(op, y)
            elif op["kind"] == "self":
                self._draw_self(op, y)
            else:
                self._draw_note(op, y)
        self.img = img
        return self

    def _draw_msg(self, op, y):
        d = self.d
        x0, x1 = self._x(op["a"]), self._x(op["b"])
        color = (40, 70, 150) if not op["ret"] else (95, 95, 115)
        if op["dashed"]:
            dashed_line(d, (x0, y), (x1, y), color, 3, dash=10, gap=7)
        else:
            d.line([(x0, y), (x1, y)], fill=color, width=3)
        direction = 1 if x1 > x0 else -1
        arrow(d, (x1 - 14 * direction, y), (x1, y), color, 3)
        f = font(23)
        w = d.textlength(op["text"], font=f)
        cx = (x0 + x1) / 2
        d.rectangle((cx - w / 2 - 10, y - 36, cx + w / 2 + 10, y - 6), fill="white")
        d.text((cx, y - 21), op["text"], font=f, fill=(30, 30, 45), anchor="mm")

    def _draw_self(self, op, y):
        d = self.d
        x = self._x(op["a"])
        d.line([(x, y - 18), (x + 62, y - 18), (x + 62, y + 18), (x + 8, y + 18)],
               fill=(60, 90, 160), width=3)
        arrow(d, (x + 24, y + 18), (x, y + 18), (60, 90, 160), 3)
        d.text((x + 74, y), op["text"], font=font(23), fill=(30, 30, 45), anchor="lm")

    def _draw_note(self, op, y):
        d = self.d
        x = self._x(op["a"])
        lines = op["text"].split("\n")
        f = font(22)
        w = max(d.textlength(t, font=f) for t in lines) + 36
        h = len(lines) * 30 + 18
        bx = min(max(14, x - w / 2), self.W - w - 14)
        d.rectangle((bx, y - h / 2, bx + w, y + h / 2), fill=(255, 249, 214),
                    outline=(170, 150, 90), width=2)
        d.multiline_text((bx + 18, y - h / 2 + 9), op["text"], font=f, fill=(70, 60, 30),
                         align="left")

    def save(self, name):
        self.render()
        self.img.save(str(ASSETS / name), format="PNG", dpi=(200, 200))
        print("saved", ASSETS / name)


def seq_s1():
    s = Seq("ЛР2, ситуация 1: однородные задачи, все этапы быстрые",
            ["Менеджер", "Исполнитель\n#1", "Исполнитель\n#2", "Исполнитель\n#N",
             "Файлы\nрезультатов", "Журнал\n(мьютекс)"])
    s.note("Менеджер", "прочитать файл заданий: M чисел")
    s.msg("Менеджер", "Исполнитель\n#1", "создать поток (N1, задержки)")
    s.msg("Менеджер", "Исполнитель\n#2", "создать поток (N2, задержки)")
    s.msg("Менеджер", "Исполнитель\n#N", "создать поток (NM, задержки)")
    s.note("Менеджер", "создать поток-наблюдатель")
    s.self_msg("Исполнитель\n#1", "чтение данных (40 мс)")
    s.self_msg("Исполнитель\n#2", "чтение данных (40 мс)")
    s.self_msg("Исполнитель\n#N", "чтение данных (40 мс)")
    s.self_msg("Исполнитель\n#1", "разложение N1 (20 мс)")
    s.self_msg("Исполнитель\n#2", "разложение N2 (20 мс)")
    s.self_msg("Исполнитель\n#N", "разложение NM (20 мс)")
    s.msg("Исполнитель\n#1", "Файлы\nрезультатов", "запись result_01.txt")
    s.msg("Исполнитель\n#2", "Файлы\nрезультатов", "запись result_02.txt")
    s.msg("Исполнитель\n#N", "Файлы\nрезультатов", "запись result_NN.txt")
    s.msg("Исполнитель\n#1", "Журнал\n(мьютекс)", "lock / строка / unlock")
    s.msg("Исполнитель\n#2", "Журнал\n(мьютекс)", "lock / строка / unlock")
    s.msg("Исполнитель\n#N", "Журнал\n(мьютекс)", "lock / строка / unlock")
    s.msg("Исполнитель\n#1", "Менеджер", "return Result (join)", dashed=True, ret=True)
    s.msg("Исполнитель\n#2", "Менеджер", "return Result (join)", dashed=True, ret=True)
    s.msg("Исполнитель\n#N", "Менеджер", "return Result (join)", dashed=True, ret=True)
    s.note("Менеджер", "итог: T_пар ≈ 74 мс, T_посл ≈ 730 мс,\nS ≈ 9.8, E ≈ 98 %")
    s.save("fig_seq_s1.png")


def seq_s2():
    s = Seq("ЛР2, ситуация 2: одна тяжёлая задача, остальные — лёгкие",
            ["Менеджер", "Исполнители\n#1…#4", "Исполнитель\n#5 (тяжёлая)",
             "Файлы\nрезультатов", "Журнал\n(мьютекс)"])
    s.note("Менеджер", "M = 8 задач: 7 лёгких + 1 тяжёлая")
    s.msg("Менеджер", "Исполнители\n#1…#4", "создать 4 потока")
    s.msg("Менеджер", "Исполнитель\n#5 (тяжёлая)", "создать поток (N = 3·10^16)")
    s.self_msg("Исполнители\n#1…#4", "чтение + разложение ≈ 16 мс")
    s.msg("Исполнители\n#1…#4", "Файлы\nрезультатов", "4 файла результатов")
    s.msg("Исполнители\n#1…#4", "Журнал\n(мьютекс)", "4 строки журнала")
    s.msg("Исполнители\n#1…#4", "Менеджер", "return Result (join)", dashed=True, ret=True)
    s.note("Исполнитель\n#5 (тяжёлая)", "разложение 3·10^16: ≈ 150 мс\n(≈ 5·10^7 пробных делений)")
    s.note("Менеджер", "ожидает самый медленный поток —\nкритический путь задаёт время")
    s.msg("Исполнитель\n#5 (тяжёлая)", "Файлы\nрезультатов", "запись result_05.txt")
    s.msg("Исполнитель\n#5 (тяжёлая)", "Журнал\n(мьютекс)", "lock / строка / unlock")
    s.msg("Исполнитель\n#5 (тяжёлая)", "Менеджер", "return Result (join)",
          dashed=True, ret=True)
    s.note("Менеджер", "T_пар ≈ 169 мс, T_посл ≈ 323 мс,\nS ≈ 1.9, E ≈ 24 %")
    s.save("fig_seq_s2.png")


def seq_s3():
    s = Seq("ЛР2, ситуация 3: медленный вывод — буферизация против записи по одной",
            ["Менеджер", "Исполнитель #i", "Файл result_i.txt", "Журнал (мьютекс)"],
            width=1600)
    s.note("Менеджер", "задача с 16–17 множителями, задержка записи 8 мс")
    s.msg("Менеджер", "Исполнитель #i", "создать поток")
    s.self_msg("Исполнитель #i", "чтение + разложение (≈ 11 мс)")
    r0 = s.row
    s.self_msg("Исполнитель #i", "буфер: одна строка со всеми множителями")
    s.msg("Исполнитель #i", "Файл result_i.txt", "1 запись (8 мс)")
    r1 = s.row
    s.frame("alt", r0, r1, "[буферизация включена]")
    s.gap(2)

    r2 = s.row
    s.self_msg("Исполнитель #i", "без буфера: 16 отдельных записей")
    s.msg("Исполнитель #i", "Файл result_i.txt", "запись №1 (8 мс)")
    s.msg("Исполнитель #i", "Файл result_i.txt", "запись №2 (8 мс)")
    s.note("Исполнитель #i", "… ещё 14 записей по 8 мс …")
    s.msg("Исполнитель #i", "Файл result_i.txt", "запись №16 (8 мс)")
    r3 = s.row
    s.frame("alt", r2, r3, "[буферизация выключена]")

    s.msg("Исполнитель #i", "Журнал (мьютекс)", "lock / строка / unlock")
    s.msg("Исполнитель #i", "Менеджер", "return Result (join)", dashed=True, ret=True)
    s.note("Менеджер", "буфер: T_пар ≈ 22 мс;  без буфера: T_пар ≈ 169 мс\nв 7.7 раза медленнее при том же объёме данных")
    s.save("fig_seq_s3.png")


if __name__ == "__main__":
    activity_lab1()
    activity_lab2()
    seq_s1()
    seq_s2()
    seq_s3()
