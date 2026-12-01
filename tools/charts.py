"""Построение графиков для отчёта (Pillow, без matplotlib)."""
from __future__ import annotations

import json
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from gfx import font, mono

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "report" / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)

COLORS = ["#1f4fd8", "#d1491f", "#1f9d55", "#8a2be2", "#c9a227", "#0f8b8d"]
GRID = "#dcdfe6"
AXIS = "#4a4a55"


def nice_ticks(lo: float, hi: float, target: int = 7) -> list[float]:
    if hi <= lo:
        return [lo]
    raw = (hi - lo) / target
    mag = 10 ** math.floor(math.log10(raw))
    step = mag * 10
    for m in (1, 2, 2.5, 5, 10):
        if raw <= m * mag:
            step = m * mag
            break
    start = math.ceil(lo / step - 1e-9) * step
    ticks, v = [], start
    while v <= hi + 1e-9 * step:
        ticks.append(round(v, 10))
        v += step
    return ticks


def fmt(value: float, pattern: str) -> str:
    try:
        return pattern.format(value)
    except Exception:
        return str(value)


class Chart:
    def __init__(self, title, xlabel, ylabel, width=1500, height=930,
                 left=155, right=75, top=175, bottom=120, ylog=False, yfmt=None):
        self.W, self.H = width, height
        self.left, self.right, self.top, self.bottom = left, right, top, bottom
        self.img = Image.new("RGB", (width, height), "white")
        self.d = ImageDraw.Draw(self.img)
        self.title, self.xlabel, self.ylabel = title, xlabel, ylabel
        self.series, self.extra = [], []
        self.xlim = self.ylim = None
        self.xticks = self.yticks = None
        self.xfmt, self.yfmt = "{:.0f}", "{:.2f}"
        self.ylog = ylog
        if yfmt:
            self.yfmt = yfmt
        self.legend_loc = "upper right"

    # ---------------------------------------------------------- данные
    def add(self, xs, ys, label, color=None, marker="o", dashed=False,
            width=4, labels=None, legend=True):
        self.series.append(dict(xs=list(xs), ys=list(ys), label=label,
                                color=color or COLORS[len(self.series) % len(COLORS)],
                                marker=marker, dashed=dashed, width=width,
                                labels=labels, legend=legend))

    def add_hline(self, y, text="", color="#888888"):
        self.extra.append(("hline", y, text, color))

    # ---------------------------------------------------------- отрисовка
    def render(self):
        d, W, H = self.d, self.W, self.H
        d.text((W // 2, 42), self.title, font=font(36, True), fill="#1d1d24", anchor="mm")

        xs = [x for s in self.series for x in s["xs"]]
        ys = [y for s in self.series for y in s["ys"]]
        ys += [e[1] for e in self.extra if e[0] == "hline"]

        if self.xlim:
            x0, x1 = self.xlim
        else:
            x0, x1 = min(xs), max(xs)
            pad = (x1 - x0) * 0.06 or 1
            x0, x1 = x0 - pad, x1 + pad
        if self.ylim:
            y0, y1 = self.ylim
        else:
            y0, y1 = min(ys), max(ys)
            pad = (y1 - y0) * 0.10 or 1
            y0, y1 = y0 - pad, y1 + pad

        if self.ylog:
            fy = math.log10
        else:
            fy = lambda v: v  # noqa: E731

        px0, py0 = self.left, self.top
        px1, py1 = W - self.right, H - self.bottom

        def sx(x):
            return px0 + (x - x0) / (x1 - x0) * (px1 - px0)

        def sy(y):
            a, b = fy(y0), fy(y1)
            return py1 - (fy(y) - a) / (b - a) * (py1 - py0)

        xt = self.xticks if self.xticks is not None else nice_ticks(x0, x1, 8)
        if self.yticks is not None:
            yt = self.yticks
        elif self.ylog:
            lo, hi = math.floor(math.log10(y0)), math.ceil(math.log10(y1))
            yt = [10.0 ** e for e in range(lo, hi + 1)]
        else:
            yt = nice_ticks(y0, y1, 7)

        for v in yt:
            if y0 - 1e-12 <= v <= y1 + 1e-12:
                y = sy(v)
                d.line([(px0, y), (px1, y)], fill=GRID, width=2)
                lab = f"1e{int(round(math.log10(v)))}" if self.ylog else fmt(v, self.yfmt)
                d.text((px0 - 14, y), lab, font=font(24), fill=AXIS, anchor="rm")
        for v in xt:
            if x0 - 1e-9 <= v <= x1 + 1e-9:
                x = sx(v)
                d.line([(x, py1), (x, py1 + 10)], fill=AXIS, width=2)
                d.text((x, py1 + 18), fmt(v, self.xfmt), font=font(24), fill=AXIS, anchor="mt")

        d.line([(px0, py1), (px1, py1)], fill=AXIS, width=3)
        d.line([(px0, py0), (px0, py1)], fill=AXIS, width=3)

        d.text(((px0 + px1) / 2, H - 48), self.xlabel, font=font(28), fill="#2a2a33", anchor="mm")
        tmp = Image.new("RGBA", (460, 50), (255, 255, 255, 0))
        td = ImageDraw.Draw(tmp)
        td.text((230, 25), self.ylabel, font=font(28), fill="#2a2a33", anchor="mm")
        tmp = tmp.rotate(90, expand=True)
        self.img.paste(tmp, (10, int((py0 + py1) / 2 - tmp.size[1] / 2)), tmp)

        for e in self.extra:
            if e[0] == "hline":
                y = sy(e[1])
                d.line([(px0, y), (px1, y)], fill=e[3], width=3)
                if e[2]:
                    d.text((px1 - 10, y - 12), e[2], font=font(22), fill=e[3], anchor="rs")

        for s in self.series:
            pts = [(sx(x), sy(y)) for x, y in zip(s["xs"], s["ys"])]
            if s["dashed"]:
                from gfx import dashed_line
                for a, b in zip(pts, pts[1:]):
                    dashed_line(d, a, b, s["color"], s["width"], dash=14, gap=9)
            elif len(pts) > 1:
                d.line(pts, fill=s["color"], width=s["width"], joint="curve")
            for x, y in pts:
                if s["marker"] == "o":
                    r = 9
                    d.ellipse((x - r, y - r, x + r, y + r), fill="white", outline=s["color"], width=4)
                elif s["marker"] == "s":
                    r = 8
                    d.rectangle((x - r, y - r, x + r, y + r), fill="white", outline=s["color"], width=4)
                elif s["marker"] == "^":
                    r = 10
                    d.polygon([(x, y - r), (x + r, y + r * 0.8), (x - r, y + r * 0.8)],
                              fill="white", outline=s["color"], width=3)
            if s["labels"]:
                for (x, y), lab in zip(pts, s["labels"]):
                    d.text((x, y - 20), lab, font=font(20), fill=s["color"], anchor="mb")

        self._legend(px0, py0, px1, py1)

    def _legend(self, px0, py0, px1, py1):
        """Горизонтальная легенда в полосе под заголовком (не перекрывает график)."""
        d = self.d
        items = [s for s in self.series if s["legend"] and s["label"]]
        if not items:
            return
        f = font(24)
        gaps = 46
        widths = [d.textlength(s["label"], font=f) + 76 for s in items]
        total = sum(widths) + gaps * (len(items) - 1)
        x = (px0 + px1) / 2 - total / 2
        y = 108
        for w, s in zip(widths, items):
            d.line([(x, y), (x + 42, y)], fill=s["color"], width=5)
            d.ellipse((x + 14, y - 7, x + 28, y + 7), fill="white", outline=s["color"], width=4)
            d.text((x + 50, y), s["label"], font=f, fill="#23232c", anchor="lm")
            x += w + gaps

    def save(self, name: str):
        self.render()
        path = ASSETS / name
        self.img.save(str(path), format="PNG", dpi=(200, 200))
        print("saved", path)


class BarChart:
    """Сгруппированная столбчатая диаграмма."""

    def __init__(self, title, xlabel, ylabel, categories, series, colors=None,
                 width=1500, height=930, value_fmt="{:.0f}", ymax=None):
        self.title, self.xlabel, self.ylabel = title, xlabel, ylabel
        self.categories = categories
        self.series = series                     # список (имя, [значения])
        self.colors = colors or COLORS
        self.W, self.H = width, height
        self.left, self.right, self.top, self.bottom = 150, 60, 175, 190
        self.value_fmt = value_fmt
        self.ymax = ymax

    def save(self, name):
        W, H = self.W, self.H
        img = Image.new("RGB", (W, H), "white")
        d = ImageDraw.Draw(img)
        d.text((W // 2, 46), self.title, font=font(36, True), fill="#1d1d24", anchor="mm")
        px0, py0, px1, py1 = self.left, self.top, W - self.right, H - self.bottom

        values = [v for _, ys in self.series for v in ys]
        ymax = self.ymax or max(values) * 1.22
        ticks = nice_ticks(0, ymax, 7)
        for t in ticks:
            y = py1 - t / ymax * (py1 - py0)
            d.line([(px0, y), (px1, y)], fill=GRID, width=2)
            d.text((px0 - 14, y), fmt(t, "{:.0f}"), font=font(24), fill=AXIS, anchor="rm")
        d.line([(px0, py0), (px0, py1)], fill=AXIS, width=3)
        d.line([(px0, py1), (px1, py1)], fill=AXIS, width=3)

        n_groups = len(self.categories)
        n_series = len(self.series)
        group_w = (px1 - px0) / n_groups
        bar_w = group_w * 0.72 / n_series
        for gi, cat in enumerate(self.categories):
            gx = px0 + gi * group_w
            for si, (nm, ys) in enumerate(self.series):
                val = ys[gi]
                x0 = gx + group_w * 0.14 + si * bar_w
                x1 = x0 + bar_w - 8
                y0 = py1 - val / ymax * (py1 - py0)
                d.rectangle((x0, y0, x1, py1), fill=self.colors[si % len(self.colors)],
                            outline="white", width=2)
                d.text(((x0 + x1) / 2, y0 - 12), fmt(val, self.value_fmt), font=font(22),
                       fill=self.colors[si % len(self.colors)], anchor="mb")
            lines = cat.split("\n")
            for k, line in enumerate(lines):
                d.text((gx + group_w / 2, py1 + 22 + k * 30), line, font=font(22),
                       fill=AXIS, anchor="mt")
        d.text(((px0 + px1) / 2, H - 42), self.xlabel, font=font(28), fill="#2a2a33", anchor="mm")
        # горизонтальная легенда в полосе под заголовком
        f = font(24)
        gaps = 46
        widths = [d.textlength(nm, font=f) + 50 for nm, _ in self.series]
        total = sum(widths) + gaps * (len(self.series) - 1)
        x = (px0 + px1) / 2 - total / 2
        for si, (nm, _) in enumerate(self.series):
            d.rectangle((x, 96, x + 24, 120), fill=self.colors[si % len(self.colors)])
            d.text((x + 32, 108), nm, font=f, fill="#23232c", anchor="lm")
            x += widths[si] + gaps
        tmp = Image.new("RGBA", (460, 50), (255, 255, 255, 0))
        td = ImageDraw.Draw(tmp)
        td.text((230, 25), self.ylabel, font=font(28), fill="#2a2a33", anchor="mm")
        tmp = tmp.rotate(90, expand=True)
        img.paste(tmp, (10, int((py0 + py1) / 2 - tmp.size[1] / 2)), tmp)
        img.save(str(ASSETS / name), format="PNG", dpi=(200, 200))
        print("saved", ASSETS / name)


def load():
    return json.loads((ROOT / "report" / "data.json").read_text(encoding="utf-8"))


def main():
    data = load()
    l1 = data["lab1"]
    impls = [("pthread", "POSIX threads"), ("stdthread", "std::thread"), ("omp", "OpenMP")]
    mark = ["o", "s", "^"]
    threads = [r["threads"] for r in l1["pthread"]["bench"]]
    xt = [1, 2, 4, 6, 8, 10, 12, 14, 16]

    # 5.2.1 -- время
    c = Chart("Время выполнения от числа потоков", "Число потоков, шт", "Время, с", yfmt="{:.3f}")
    c.xlim, c.xticks = (0.5, max(threads) + 0.5), xt
    for i, (key, label) in enumerate(impls):
        c.add([r["threads"] for r in l1[key]["bench"]], [r["time"] for r in l1[key]["bench"]],
              label, color=COLORS[i], marker=mark[i])
    c.save("ch_time.png")

    # 5.2.2 -- ускорение
    c = Chart("Ускорение от числа потоков", "Число потоков, шт", "Ускорение S = t1 / tT", yfmt="{:.1f}")
    c.xlim, c.xticks = (0.5, max(threads) + 0.5), xt
    for i, (key, label) in enumerate(impls):
        c.add([r["threads"] for r in l1[key]["bench"]], [r["speedup"] for r in l1[key]["bench"]],
              label, color=COLORS[i], marker=mark[i])
    c.save("ch_speedup.png")

    # 5.2.3 -- эффективность
    c = Chart("Эффективность использования потоков", "Число потоков, шт",
              "Эффективность E = S / p, %", yfmt="{:.0f}")
    c.xlim, c.xticks, c.ylim = (0.5, max(threads) + 0.5), xt, (0, 110)
    for i, (key, label) in enumerate(impls):
        c.add([r["threads"] for r in l1[key]["bench"]], [r["efficiency"] for r in l1[key]["bench"]],
              label, color=COLORS[i], marker=mark[i])
    c.add_hline(100, "идеал: 100 %")
    c.save("ch_efficiency.png")

    # 5.2.4 -- результаты вычислений
    ref = l1["pthread"]["main"].get("reference", 1.3882724299127651)
    c = Chart("Результаты вычислений (значение интеграла)", "Число потоков, шт",
              "I, отн. ед.", yfmt="{:.8f}")
    c.xlim, c.xticks = (0.5, max(threads) + 0.5), xt
    vals = [r["value"] for k, _ in impls for r in l1[k]["bench"]] + [ref]
    c.ylim = (min(vals) - 6e-9, max(vals) + 6e-9)
    for i, (key, label) in enumerate(impls):
        c.add([r["threads"] for r in l1[key]["bench"]], [r["value"] for r in l1[key]["bench"]],
              label, color=COLORS[i], marker=mark[i])
    c.add_hline(ref, "эталон 1.38827243")
    c.save("ch_result.png")

    # 5.2.5 -- идеальное и фактическое ускорение
    c = Chart("Идеальное и фактическое ускорение", "Число потоков, шт", "Ускорение", yfmt="{:.1f}")
    c.xlim, c.xticks = (0.5, max(threads) + 0.5), xt
    c.add(threads, threads, "идеальное S = p", color="#7a7a85", marker="-", dashed=True, width=3)
    for i, (key, label) in enumerate(impls):
        c.add([r["threads"] for r in l1[key]["bench"]], [r["speedup"] for r in l1[key]["bench"]],
              label, color=COLORS[i], marker=mark[i])
    c.save("ch_ideal.png")

    # 5.2.6 -- эффективность относительно идеала
    c = Chart("Эффективность относительно идеального ускорения", "Число потоков, шт",
              "S факт / p, %", yfmt="{:.0f}")
    c.xlim, c.xticks, c.ylim = (0.5, max(threads) + 0.5), xt, (0, 110)
    c.add(threads, [100.0] * len(threads), "идеал", color="#7a7a85", marker="-", dashed=True, width=3)
    for i, (key, label) in enumerate(impls):
        c.add([r["threads"] for r in l1[key]["bench"]], [r["efficiency"] for r in l1[key]["bench"]],
              label, color=COLORS[i], marker=mark[i])
    c.save("ch_eff_ideal.png")

    # сходимость метода
    rf = l1["pthread"]["refine"]
    valid = {}
    for eps, items in rf.items():
        for it in items:
            valid.setdefault(it["n"], it["value"])
    ns = sorted(valid)
    errs = [abs(valid[n] - ref) for n in ns]
    c = Chart("Сходимость метода левых прямоугольников", "Число разбиений n, шт",
              "Абсолютная погрешность |I(n) − I*|", ylog=True)
    c.add(ns, errs, "погрешность метода", color=COLORS[0], marker="o")
    c.add(ns, [2.0 / n for n in ns], "оценка O(h)", color=COLORS[1], marker="-", dashed=True, width=3)
    c.ylim = (1e-9, 1e-1)
    c.xticks = [200, 400, 800, 1600, 3200, 6400]
    c.save("ch_convergence.png")

    # ------------------------------------------------------------- ЛР2
    l2 = data["lab2"]
    cats = ["Ситуация 1\nоднородные", "Ситуация 2\nтяжёлая задача", "Ситуация 3\nмедленный вывод"]
    seq = [l2["s1_pthread"]["sequential_ms"], l2["s2_pthread"]["sequential_ms"],
           l2["s3_unbuf_pthread"]["sequential_ms"]]
    par = [l2["s1_pthread"]["parallel_ms"], l2["s2_pthread"]["parallel_ms"],
           l2["s3_unbuf_pthread"]["parallel_ms"]]
    BarChart("ЛР2. Последовательное и параллельное выполнение", "Ситуация моделирования",
             "Время выполнения, мс", cats,
             [("последовательно", seq), ("параллельно", par)]).save("ch_lab2_scenarios.png")

    buf = [l2["s3_buf_pthread"]["parallel_ms"], l2["s3_unbuf_pthread"]["parallel_ms"]]
    BarChart("ЛР2. Влияние буферизации на время вывода", "Режим записи результатов",
             "Время выполнения, мс", ["с буферизацией", "без буферизации"],
             [("время, мс", buf)], colors=[COLORS[2]], value_fmt="{:.1f}",
             ymax=max(buf) * 1.3).save("ch_lab2_buffering.png")

    # ------------------------------------------------------------- ЛР3
    vals = [l1["pthread"]["bench"][7]["speedup"], l1["stdthread"]["bench"][7]["speedup"],
            l1["omp"]["bench"][7]["speedup"]]
    BarChart("ЛР3. Сравнение технологий параллелизма", "Технология параллелизма",
             "Ускорение при 8 потоках", ["POSIX threads", "std::thread", "OpenMP"],
             [("ускорение", vals)], value_fmt="{:.2f}", ymax=max(vals) * 1.35).save("ch_lab3_compare.png")


if __name__ == "__main__":
    main()
