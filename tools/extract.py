"""Разбор сохранённых выводов программ в data.json для отчёта.

Для ЛР1 используются 3 цикла измерений (файлы lab1_<impl>_c<N>_out.txt):
по каждой конфигурации берётся минимальное время (лучший результат),
после чего ускорение и эффективность пересчитываются от времени при 1 потоке.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]          # parallel_labs/
RUNS = ROOT / "runs"
OUT = ROOT / "report" / "data.json"

ROW_RE = re.compile(
    r"\|\s*(\d+)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*%")
REFINE_RE = re.compile(r"\|\s*(\d+)\s*\|\s*([\d.]+)\s*\|\s*([\d.e+-]+)\s*\|\s*([\d.]+)\s*\|")


def parse_lab1(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    rows = [{"threads": int(m.group(1)), "time": float(m.group(2)),
             "value": float(m.group(3)), "speedup": float(m.group(4)),
             "efficiency": float(m.group(5))} for m in ROW_RE.finditer(text)]

    # в выводе две таблицы: "основное вычисление" (одна строка) и тест (1..max).
    # Оставляем монотонно возрастающую последовательность, начинающуюся с 1.
    bench = []
    for r in rows:
        if not bench or r["threads"] == bench[-1]["threads"] + 1:
            bench.append(r)
        elif r["threads"] == 1:
            bench = [r]

    refine = {}
    for m in re.finditer(r"eps = ([\d.e+-]+)(.*?)(?=Уточнение|Готово)", text, re.S):
        refine[m.group(1)] = [
            {"n": int(x.group(1)), "value": float(x.group(2)),
             "diff": float(x.group(3)), "refined": float(x.group(4))}
            for x in REFINE_RE.finditer(m.group(2))]

    main = {}
    for key, pat, conv in (
            ("value", r"результат\s*:\s*([\d.]+)", float),
            ("time", r"время\s*:\s*([\d.]+) с", float),
            ("reference", r"эталон\s*:\s*([\d.]+)", float),
            ("abs_err", r"абс\. погрешность:\s*([\d.e+-]+)", float),
            ("rel_err", r"отн\. погрешность:\s*([\d.e+-]+)", float),
            ("divergence", r"расхождение\s*:\s*([\d.e+-]+)", float),
            ("threads", r"потоков = (\d+)", int),
    ):
        m = re.search(pat, text)
        if m:
            main[key] = conv(m.group(1))
    return {"main": main, "bench": bench, "refine": refine}


def merge_lab1(parsed: list[dict]) -> dict:
    by_t = {}
    for r in parsed:
        for row in r["bench"]:
            t = row["threads"]
            if t not in by_t or row["time"] < by_t[t]["time"]:
                by_t[t] = dict(row)
    bench = [by_t[t] for t in sorted(by_t)]
    if not bench:
        return {"main": {}, "bench": [], "refine": {}}
    t1 = bench[0]["time"]
    for row in bench:
        row["speedup"] = t1 / row["time"]
        row["efficiency"] = row["speedup"] / row["threads"] * 100.0

    # текстовые значения берём из первого цикла (n, эталон, погрешности)
    first = parsed[0]
    main = dict(first["main"])
    best = min(parsed, key=lambda r: r["main"].get("time", 1e9))
    main["value"] = best["main"].get("value", main.get("value"))
    main["t1"] = t1
    target = main.get("threads") or 8
    match = [r for r in bench if r["threads"] == target]
    if match:
        main["tT"] = match[0]["time"]
        main["speedup"] = match[0]["speedup"]
        main["efficiency"] = match[0]["efficiency"]
    main["refine_src"] = first["refine"]
    return {"main": main, "bench": bench, "refine": first["refine"]}


def parse_lab2(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    res = {}
    for key, pat in (
            ("parallel_ms", r"параллельно\s*:\s*([\d.]+) мс"),
            ("sequential_ms", r"последовательно\s*:\s*([\d.]+) мс"),
            ("speedup", r"ускорение\s*:\s*([\d.]+)"),
            ("efficiency", r"эффективность\s*:\s*([\d.]+)"),
    ):
        m = re.search(pat, text)
        if m:
            res[key] = float(m.group(1))
    res["files"] = [int(a) for a, b in re.findall(r"файлов результатов создано: (\d+) из (\d+)", text)]
    tasks = []
    for m in re.finditer(
            r"\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\S+)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*"
            r"\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|", text):
        tasks.append({"id": int(m.group(1)), "n": int(m.group(2)), "factors": m.group(3),
                      "read": float(m.group(4)), "compute": float(m.group(5)),
                      "write": float(m.group(6)), "total": float(m.group(7))})
    res["tasks"] = tasks
    m = re.search(r"\((?:исполнителей|потоков):\s*(\d+)\)", text)
    res["threads"] = int(m.group(1)) if m else None
    return res


def main():
    data = {"lab1": {}, "lab2": {}}
    for key in ("pthread", "stdthread", "omp"):
        files = sorted((RUNS / "lab1").glob(f"lab1_{key}_c*_out.txt"))
        if not files:
            files = [RUNS / "lab1" / f"lab1_{key}_out.txt"]
        data["lab1"][key] = merge_lab1([parse_lab1(p) for p in files])

    for name, fname in (
            ("s1_pthread", "s1_pthread.txt"), ("s1_omp", "s1_omp.txt"),
            ("s2_pthread", "s2_pthread.txt"), ("s2_omp", "s2_omp.txt"),
            ("s3_buf_pthread", "s3_pthread_buf.txt"), ("s3_unbuf_pthread", "s3_pthread_unbuf.txt"),
            ("s3_buf_omp", "s3_omp_buf.txt"), ("s3_unbuf_omp", "s3_omp_unbuf.txt")):
        data["lab2"][name] = parse_lab2(RUNS / "lab2" / fname)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print("written", OUT)
    for k, v in data["lab1"].items():
        b = v["bench"]
        print(k, "t1=%.4f" % b[0]["time"], "max speedup=%.2f" % b[-1]["speedup"],
              "rows", len(b), "main", v["main"].get("value"))
    for k, v in data["lab2"].items():
        print(k, v.get("parallel_ms"), v.get("sequential_ms"), v.get("speedup"),
              "tasks:", len(v["tasks"]))


if __name__ == "__main__":
    main()
