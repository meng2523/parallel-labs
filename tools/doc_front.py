"""Общие блоки для трёх отдельных отчётов по ЛР № 1, № 2 и № 3:
титульный лист, содержание, введение, приложение, перенумерация разделов."""
from __future__ import annotations

import re

from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt

from report_core import Report
from repo_config import REPO_URL


def _spacer(doc, n: int):
    for _ in range(n):
        p = doc.add_paragraph()
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        p.add_run("").font.size = Pt(8)


def _center_line(doc, text, size, bold=False, after=6):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.line_spacing = 1.15
    run = p.add_run(text)
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.name = "Times New Roman"


# ------------------------------------------------------------ титульный лист
def title_page(r: Report, lab_no: int, lab_title: str, variant: str = "8"):
    doc = r.doc
    for text, size, bold in (
            ("МИНИСТЕРСТВО НАУКИ И ВЫСШЕГО ОБРАЗОВАНИЯ", 14, True),
            ("РОССИЙСКОЙ ФЕДЕРАЦИИ", 14, True),
            ("", 12, False),
            ("______________________________________________________", 13, False),
            ("(наименование образовательной организации)", 11, False),
            ("", 12, False),
            ("Кафедра _____________________________________________", 14, False),
    ):
        _center_line(doc, text, size, bold, after=2)

    _spacer(doc, 2)
    for text, size, bold in (
            ("ОТЧЁТ", 26, True),
            (f"по лабораторной работе № {lab_no}", 17, False),
            (lab_title, 15, True),
            ("по дисциплине «Параллельное программирование»", 14, False),
            (f"Вариант {variant}", 16, True),
    ):
        _center_line(doc, text, size, bold, after=8)

    _spacer(doc, 4)
    for line in (
            "Выполнил(а): студент(ка) группы ______________",
            "______________________________________________",
            "",
            "Проверил(а): _________________________________",
            "______________________________________________",
    ):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.left_indent = Cm(8.5)
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        run = p.add_run(line)
        run.font.size = Pt(13)
        run.font.name = "Times New Roman"

    _spacer(doc, 6)
    _center_line(doc, "2026 г.", 14, False, after=0)


# ----------------------------------------------------------------- содержание
def contents(r: Report, items: list[str]):
    r.h1("СОДЕРЖАНИЕ")
    for item in items:
        depth = 0
        text = item
        while text.startswith("  "):
            depth += 1
            text = text[2:]
        p = r.doc.add_paragraph()
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.left_indent = Cm(0.6 + 0.9 * depth)
        p.paragraph_format.space_after = Pt(1)
        p.paragraph_format.line_spacing = 1.15
        run = p.add_run(text)
        run.font.size = Pt(13)
        run.font.name = "Times New Roman"
        run.font.bold = depth == 0


# ------------------------------------------------------------------- введение
def platform_table(r: Report):
    r.table(["Компонент", "Характеристика"],
            [["Процессор", "AMD Ryzen 9 7940HX: 16 физических ядер, 32 логических потока (SMT), "
                           "базовая частота 2,4 ГГц, максимальная частота 5,2 ГГц"],
             ["Оперативная память", "32 ГБ DDR5"],
             ["Операционная система", "Windows 11"],
             ["Компилятор", "MSVC 19.41 (Visual Studio 2022), режим /O2, стандарт C++17"],
             ["OpenMP", "библиотека vcomp (поддержка стандарта OpenMP 2.0)"],
             ["Таймер", "std::chrono::steady_clock / omp_get_wtime()"]],
            "Аппаратно-программная платформа экспериментов", widths=[4.6, 10.0],
            align_center_cols=[])


def methodology(r: Report, note_lab2: bool = False):
    r.h2("Методика измерений")
    if note_lab2:
        r.p("Для каждой ситуации программа выполняет два прогона одного и того же набора "
            "задач: параллельный (исполнитель на задачу) и последовательный, который служит "
            "базовой линией для расчёта ускорения. Ускорение считается как S = T_посл / T_пар, "
            "эффективность E = S / M · 100 %, где M — число задач (исполнителей).")
        r.p("Задержки этапов (чтение, вычисление, запись) задаются ключами командной строки "
            "и имитируют реальные затраты: обращение к внешнему источнику данных, работу "
            "медленного вычислителя и запись на медленное устройство. Такая организация "
            "позволяет воспроизводить разные ситуации без перекомпиляции программы.")
    else:
        r.p("Для каждой конфигурации (число потоков p) программа выполняет пять запусков "
            "вычислительного участка и сохраняет лучшее (минимальное) время. Перед каждой "
            "конфигурацией и между запусками выдерживается пауза, чтобы снизить влияние "
            "теплового троттлинга процессора; весь цикл измерений повторяется три раза, после "
            "чего для каждой конфигурации берётся лучшее время по всем циклам. Ускорение "
            "считается как S = t1 / tp, где t1 — время выполнения в один поток, tp — время "
            "выполнения на p потоках; эффективность E = S / p · 100 %.")
        r.p("Такая методика важна для ноутбука: при длительной нагрузке на все ядра частота "
            "процессора снижается примерно вдвое по сравнению с Turbo Boost одного-двух ядер, "
            "поэтому разовые замеры «подряд» дают заниженные и плохо воспроизводимые "
            "результаты.")


def data_table_lab1(r: Report):
    r.h2("Вариант задания")
    r.p("Номер варианта — 8. Исходные данные варианта приведены в таблице.")
    r.table(["Параметр", "Значение"],
            [["Подынтегральная функция f(x)", "√x · e^(−x/2)"],
             ["Отрезок интегрирования [a; b]", "[2; 10]"],
             ["Требуемая точность ε", "10^−2 и 10^−3"],
             ["Метод численного интегрирования", "метод левых прямоугольников"]],
            "Исходные данные варианта 8", widths=[7.0, 7.5])


def data_table_lab2(r: Report):
    r.h2("Вариант задания")
    r.p("Номер варианта — 8. Исходные данные варианта приведены в таблице.")
    r.table(["Параметр", "Значение"],
            [["Модель взаимодействия потоков", "мд1 — делегирование (исполнитель на задачу)"],
             ["Тип задачи", "рм — разложение числа на простые множители"],
             ["Исходные данные задачи", "одно натуральное число"],
             ["Результат задачи", "последовательность простых множителей"],
             ["Файлы результатов", "собственный файл у каждого исполнителя"]],
            "Исходные данные варианта 8", widths=[7.0, 7.5])


def github_note(r: Report, path: str = "parallel_labs"):
    r.p("Исходный код проекта размещён в репозитории: "
        f"{REPO_URL} (каталог {path}). Ниже приведены полные тексты программ.")


# ------------------------------------------------------------- перенумерация
def _set_heading_text(p, text: str):
    if p.runs:
        p.runs[0].text = text
        for extra in p.runs[1:]:
            extra._element.getparent().remove(extra._element)


def renumber(r: Report, mapping: dict[str, str], h1_text: str):
    """Переписывает номера разделов: 1.5.2 -> 5.2.1 и т. п."""
    for p in r.doc.paragraphs:
        style = p.style.name
        if not style.startswith("Heading"):
            continue
        text = p.text
        if style == "Heading 1":
            if text[:2] in ("1 ", "2 ", "3 "):
                _set_heading_text(p, h1_text)
            continue
        m = re.match(r"^(\d+(?:\.\d+)+)\s+(.*)$", text)
        if not m:
            continue
        key, rest = m.group(1), m.group(2)
        rest = re.sub(r"\s*\(п\. [\d.]+(?: задания)?\)", "", rest)
        if key in mapping:
            _set_heading_text(p, f"{mapping[key]} {rest}")


# ------------------------------------------------------------------ приложения
def appendix(r: Report, kind: str):
    r.h1("ПРИЛОЖЕНИЕ. Сборка и запуск")
    r.p(f"Исходный код проекта размещён в репозитории {REPO_URL} (каталоги lab1 и lab2).")
    if kind == "lab1":
        r.p("Структура проекта (каталог lab1):")
        r.code_inline("lab1/src/lab1_pthread.cpp    -- интегрирование на POSIX threads\n"
                      "lab1/src/lab1_stdthread.cpp  -- интегрирование на std::thread\n"
                      "lab1/src/lab1_omp.cpp        -- интегрирование на OpenMP (ЛР № 3)\n"
                      "compat/pthread.h             -- POSIX-слой для сборки в MSVC\n"
                      "build.ps1, Makefile          -- сборка проекта", font_size=8.5)
        r.code_inline("g++ -std=c++17 -O3 -pthread lab1/src/lab1_pthread.cpp   -o lab1_pthread\n"
                      "g++ -std=c++17 -O3 -pthread lab1/src/lab1_stdthread.cpp -o lab1_stdthread\n"
                      "powershell -ExecutionPolicy Bypass -File .\\build.ps1   # Windows, MSVC",
                      font_size=9)
        r.p("Запуск: программа запрашивает n (число разбиений), T (число потоков для расчёта) "
            "и Tmax (максимальное число потоков для теста). Пример: 50000000, 8, 16.")
    elif kind == "lab2":
        r.p("Структура проекта (каталог lab2):")
        r.code_inline("lab2/src/lab2_pthread.cpp  -- модель «мд1» на POSIX threads\n"
                      "lab2/src/lab2_omp.cpp      -- модель «мд1» на OpenMP (ЛР № 3)\n"
                      "lab2/data/tasks_s1.txt     -- задания ситуации 1\n"
                      "lab2/data/tasks_s2.txt     -- задания ситуации 2\n"
                      "lab2/data/tasks_s3.txt     -- задания ситуации 3\n"
                      "lab2/out/                  -- файлы результатов и журналы\n"
                      "compat/pthread.h           -- POSIX-слой для сборки в MSVC",
                      font_size=8.5)
        r.code_inline("g++ -std=c++17 -O2 -pthread lab2/src/lab2_pthread.cpp -o lab2_pthread\n"
                      "powershell -ExecutionPolicy Bypass -File .\\build.ps1   # Windows, MSVC",
                      font_size=9)
        r.p("Запуск (пример ситуации 1):")
        r.code_inline("lab2_pthread.exe --tasks data/tasks_s1.txt --out out/s1 "
                      "--read-delay 40 --compute-delay 20 --write-delay 10", font_size=9)
    else:
        r.p("OpenMP-версии собраны из тех же каталогов, что и основные программы:")
        r.code_inline("lab1/src/lab1_omp.cpp   -- ЛР № 1 средствами OpenMP\n"
                      "lab2/src/lab2_omp.cpp   -- ЛР № 2 (модель «мд1») средствами OpenMP",
                      font_size=8.5)
        r.code_inline("g++ -std=c++17 -O3 -fopenmp lab1/src/lab1_omp.cpp -o lab1_omp\n"
                      "g++ -std=c++17 -O2 -fopenmp lab2/src/lab2_omp.cpp -o lab2_omp\n"
                      "cl /O2 /std:c++17 /utf-8 /openmp lab1_omp.cpp   # Windows, MSVC",
                      font_size=9)
        r.p("Запуск lab2_omp.exe повторяет ключи pthread-версии; число потоков задаётся "
            "дополнительным ключом --threads.")
