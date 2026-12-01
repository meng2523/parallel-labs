"""Сборка итогового отчёта DOCX."""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from report_core import Report, ROOT
from report_front import title_page, contents, introduction
from report_lab1 import lab1
from report_lab2 import lab2
from report_lab3 import lab3
from repo_config import REPO_URL


def conclusion(r: Report, data: dict):
    def fmt(x, nd=2):
        return f"{x:.{nd}f}".replace(".", ",")

    l1 = data["lab1"]["pthread"]["bench"]
    l2 = data["lab2"]
    r.h1("ЗАКЛЮЧЕНИЕ")
    r.p("В ходе выполнения цикла лабораторных работ освоены три технологии "
        "многопоточного программирования — POSIX threads, std::thread и OpenMP — и "
        "отработаны основные приёмы: статическое и динамическое распределение работы, "
        "возврат результатов через join, защита общих данных мьютексом, оповещение через "
        "условную переменную, буферизация вывода и измерение ускорения с эффективностью.")
    r.p("Лабораторная работа № 1 показала, что вычислительно однородная задача "
        "интегрирования распараллеливается почти идеально по структуре; фактическое "
        f"ускорение ограничено аппаратурой. На {l1[-1]['threads']} потоках получено ускорение "
        f"{fmt(l1[-1]['speedup'])} при эффективности около {fmt(l1[-1]['efficiency'], 0)} %; "
        "причина — снижение частоты процессора при многопоточной нагрузке и разделение "
        "ресурсов ядра SMT-потоками. Точность вычислений от числа потоков не зависит: "
        "погрешность относительно эталона определяется шагом h и составляет порядка 10^-8.")
    r.p("Лабораторная работа № 2 показала сильные и слабые стороны модели делегирования: "
        f"на однородном наборе задач достигнуто ускорение {fmt(l2['s1_pthread']['speedup'])} "
        f"при эффективности {fmt(l2['s1_pthread']['efficiency'], 1)} %, однако одна тяжёлая "
        f"задача снижает ускорение до {fmt(l2['s2_pthread']['speedup'])}, а отсутствие "
        "буферизации увеличивает время в "
        f"{fmt(l2['s3_unbuf_pthread']['parallel_ms'] / l2['s3_buf_pthread']['parallel_ms'], 1)} "
        "раза. Это подтверждает, что для неравномерных нагрузок необходимы динамическое "
        "распределение задач и накопление результатов в памяти.")
    r.p("Лабораторная работа № 3 показала, что OpenMP решает обе задачи существенно "
        "компактнее (объём кода сокращается примерно вдвое) при практически том же времени "
        "выполнения: различия с pthread- и std::thread-версиями не превышают 2—3 %. Для "
        "регулярных вычислений OpenMP предпочтителен; для сложных схем взаимодействия "
        "остаются полезными явные потоки.")
    r.p("Полученные результаты согласуются с теорией параллельных вычислений: ускорение "
        "всегда ниже идеального, эффективность падает с ростом числа потоков, а основными "
        "ограничителями являются последовательная часть алгоритма, неравномерность загрузки "
        "и физические пределы аппаратуры.")

    # ---------------------------------------------------------- приложение
    r.h1("ПРИЛОЖЕНИЕ А. Структура проекта и сборка")
    r.p("Полный исходный код размещён в репозитории: "
        f"{REPO_URL}. Структура проекта:")
    tree = """parallel_labs/
  compat/pthread.h            -- POSIX-слой для сборки pthread-программ в MSVC
  lab1/src/lab1_pthread.cpp   -- ЛР1, POSIX threads
  lab1/src/lab1_stdthread.cpp -- ЛР1, std::thread
  lab1/src/lab1_omp.cpp       -- ЛР1, OpenMP
  lab2/src/lab2_pthread.cpp   -- ЛР2, модель «мд1» на pthread
  lab2/src/lab2_omp.cpp       -- ЛР2 (ЛР3), модель «мд1» на OpenMP
  lab2/data/tasks_s1.txt      -- задания ситуации 1
  lab2/data/tasks_s2.txt      -- задания ситуации 2
  lab2/data/tasks_s3.txt      -- задания ситуации 3
  lab2/out/                   -- файлы результатов и журналы
  tools/                      -- скрипты измерений и построения отчёта
  build.ps1                   -- сборка всех программ (MSVC)
  build_env.ps1               -- подключение окружения MSVC
  Makefile                    -- сборка всех программ (g++)"""
    r.code_inline(tree, font_size=8.5)

    r.h2("А.1 Сборка под Linux")
    r.code_inline("make all          # или вручную:\n"
                  "g++ -std=c++17 -O3 -pthread lab1/src/lab1_pthread.cpp   -o lab1_pthread\n"
                  "g++ -std=c++17 -O3 -pthread lab1/src/lab1_stdthread.cpp -o lab1_stdthread\n"
                  "g++ -std=c++17 -O3 -fopenmp lab1/src/lab1_omp.cpp       -o lab1_omp\n"
                  "g++ -std=c++17 -O2 -pthread lab2/src/lab2_pthread.cpp   -o lab2_pthread\n"
                  "g++ -std=c++17 -O2 -fopenmp lab2/src/lab2_omp.cpp       -o lab2_omp",
                  font_size=9)
    r.p("На Linux каталог compat не используется: подключается системный <pthread.h>. "
        "Каталог compat добавлен в путь поиска заголовков только при сборке в MSVC, где "
        "реализации POSIX threads нет; сам исходный код pthread-программ при этом остаётся "
        "стандартным и переносимым.")

    r.h2("А.2 Сборка под Windows (MSVC)")
    r.code_inline("powershell -ExecutionPolicy Bypass -File .\\build.ps1", font_size=9)
    r.p("Скрипт build.ps1 подключает окружение Visual Studio (build_env.ps1) и собирает все "
        "пять программ в каталоги lab1/build и lab2/build с ключами /O2, /std:c++17, "
        "/utf-8 и /openmp.")

    r.h2("А.3 Запуск экспериментов")
    r.code_inline(
        "lab1_pthread.exe      # ввод: n = 50000000, T = 8, Tmax = 16\n"
        "lab1_stdthread.exe\n"
        "lab1_omp.exe\n"
        "lab2_pthread.exe --tasks lab2/data/tasks_s1.txt --out lab2/out/s1 "
        "--read-delay 40 --compute-delay 20 --write-delay 10\n"
        "lab2_pthread.exe --tasks lab2/data/tasks_s2.txt --out lab2/out/s2 "
        "--read-delay 10 --compute-delay 5 --write-delay 5\n"
        "lab2_pthread.exe --tasks lab2/data/tasks_s3.txt --out lab2/out/s3b "
        "--write-delay 8 --buffered\n"
        "lab2_pthread.exe --tasks lab2/data/tasks_s3.txt --out lab2/out/s3u "
        "--write-delay 8 --unbuffered\n"
        "lab2_omp.exe --tasks lab2/data/tasks_s1.txt --out lab2/out/s1_omp --threads 10",
        font_size=9)


def main():
    data = json.loads((ROOT / "report" / "data.json").read_text(encoding="utf-8"))
    r = Report()
    title_page(r)
    contents(r)
    introduction(r, data)
    lab1(r, data)
    lab2(r, data)
    lab3(r, data)
    conclusion(r, data)
    out = ROOT / "report" / "Отчет_ЛР1-3_Параллельное_программирование.docx"
    r.save(out)
    print("saved", out, out.stat().st_size, "bytes")
    print("figures:", r.fig_no, "tables:", r.tab_no)


if __name__ == "__main__":
    main()
