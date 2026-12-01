"""Приведение исходников к ширине строки <= 88 символов (для листингов в отчёте)."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

LAB1 = ["lab1/src/lab1_pthread.cpp", "lab1/src/lab1_stdthread.cpp", "lab1/src/lab1_omp.cpp"]

COMMON = [
    ('    std::printf("  +------------+-------------------+------------------+-------------------+\\n");\n'
     '    std::printf("  |      n     |       I(n)        | |I(2n)-I(n)|    |    I уточнённое   |\\n");\n'
     '    std::printf("  +------------+-------------------+------------------+-------------------+\\n");',
     '    std::printf("  +------------+-------------------+------------------+"\n'
     '                "-------------------+\\n");\n'
     '    std::printf("  |      n     |       I(n)        | |I(2n)-I(n)|    |"\n'
     '                "    I уточнённое   |\\n");\n'
     '    std::printf("  +------------+-------------------+------------------+"\n'
     '                "-------------------+\\n");'),

    ('    std::printf("  +---------+--------------+-------------------+--------------+----------------+\\n");',
     '    std::printf("  +---------+--------------+-------------------+--------------+"\n'
     '                "----------------+\\n");'),

    ('    std::printf("  | Потоки  |  Время, с    |     Результат     |  Ускорение   | Эффективность  |\\n");',
     '    std::printf("  | Потоки  |  Время, с    |     Результат     |  Ускорение   |"\n'
     '                " Эффективность  |\\n");'),

    ('    if (std::scanf("%lld", &n) != 1 || n <= 0) { std::fprintf(stderr, "неверное n\\n"); return 1; }',
     '    if (std::scanf("%lld", &n) != 1 || n <= 0) {\n'
     '        std::fprintf(stderr, "неверное n\\n");\n'
     '        return 1;\n'
     '    }'),

    ('    if (std::scanf("%d", &threads) != 1 || threads <= 0) { std::fprintf(stderr, "неверное число потоков\\n"); return 1; }',
     '    if (std::scanf("%d", &threads) != 1 || threads <= 0) {\n'
     '        std::fprintf(stderr, "неверное число потоков\\n");\n'
     '        return 1;\n'
     '    }'),

    ('    if (std::scanf("%d", &max_threads) != 1 || max_threads < 1) { std::fprintf(stderr, "неверное число потоков\\n"); return 1; }',
     '    if (std::scanf("%d", &max_threads) != 1 || max_threads < 1) {\n'
     '        std::fprintf(stderr, "неверное число потоков\\n");\n'
     '        return 1;\n'
     '    }'),

    ('    std::printf("\\n  Тестирование производительности (%d запусков, лучшее время)\\n", reps);',
     '    std::printf("\\n  Тестирование производительности (%d запусков, лучшее время)\\n",\n'
     '                reps);'),

    ('        print_row(t, best[static_cast<size_t>(t)], val[static_cast<size_t>(t)], best[1]);',
     '        print_row(t, best[static_cast<size_t>(t)], val[static_cast<size_t>(t)],\n'
     '                  best[1]);'),

    ('    std::printf("\\n  Итог: однопоточное время %.6f с, %d поток(ов) -- %.6f с\\n", t1, threads, tT);',
     '    std::printf("\\n  Итог: однопоточное время %.6f с, %d поток(ов) -- %.6f с\\n",\n'
     '                t1, threads, tT);'),
]

STD_ONLY = [
    ('static void partial_sum(double a, double h, long long begin, long long end, double* out) {',
     'static void partial_sum(double a, double h, long long begin, long long end,\n'
     '                        double* out) {'),
]

LAB2 = {
    "lab2/src/lab2_pthread.cpp": [
        ('static bool write_result(const std::string& path, const Result& r, bool buffered, int write_delay) {',
         'static bool write_result(const std::string& path, const Result& r, bool buffered,\n'
         '                         int write_delay) {'),
        ('        std::printf("[%6.3f] наблюдатель: завершено %d из %d задач\\n", t, g_done, g_total);',
         '        std::printf("[%6.3f] наблюдатель: завершено %d из %d задач\\n", t,\n'
         '                    g_done, g_total);'),
        ('static double run_sequential(const std::vector<unsigned long long>& tasks, const std::string& out_dir) {',
         'static double run_sequential(const std::vector<unsigned long long>& tasks,\n'
         '                             const std::string& out_dir) {'),
        ('        std::snprintf(path, sizeof(path), "%s/seq_result_%02d.txt", out_dir.c_str(), r.id);',
         '        std::snprintf(path, sizeof(path), "%s/seq_result_%02d.txt",\n'
         '                      out_dir.c_str(), r.id);'),
        ('    std::printf("  файл заданий : %s (%zu задач)\\n", P.tasks_file.c_str(), tasks.size());',
         '    std::printf("  файл заданий : %s (%zu задач)\\n", P.tasks_file.c_str(),\n'
         '                tasks.size());'),
        ('        std::snprintf(path, sizeof(path), "%s/result_%02d.txt", P.out_dir.c_str(), i + 1);',
         '        std::snprintf(path, sizeof(path), "%s/result_%02d.txt",\n'
         '                      P.out_dir.c_str(), i + 1);'),
        ('            r.id, r->value, fac.c_str(),\n'
         '                    r->t_read, r->t_compute, r->t_write, r->t_total);',
         '            r.id, r->value, fac.c_str(),\n'
         '            r->t_read, r->t_compute, r->t_write, r->t_total);'),
    ],
    "lab2/src/lab2_omp.cpp": [
        ('static bool write_result(const std::string& path, const Result& r, bool buffered, int write_delay) {',
         'static bool write_result(const std::string& path, const Result& r, bool buffered,\n'
         '                         int write_delay) {'),
        ('        std::snprintf(path, sizeof(path), "%s/seq_result_%02d.txt", P.out_dir.c_str(), r.id);',
         '        std::snprintf(path, sizeof(path), "%s/seq_result_%02d.txt",\n'
         '                      P.out_dir.c_str(), r.id);'),
        ('    std::printf("  файл заданий : %s (%zu задач)\\n", P.tasks_file.c_str(), tasks.size());',
         '    std::printf("  файл заданий : %s (%zu задач)\\n", P.tasks_file.c_str(),\n'
         '                tasks.size());'),
        ('        std::snprintf(path, sizeof(path), "%s/result_%02d.txt", P.out_dir.c_str(), i + 1);',
         '        std::snprintf(path, sizeof(path), "%s/result_%02d.txt",\n'
         '                      P.out_dir.c_str(), i + 1);'),
    ],
}

# общий блок таблицы задач (одинаков в lab2_pthread и lab2_omp)
LAB2_BORDER_OLD = (
    '    std::printf("  +----+----------------------+----------------------+--------+--------+--------+--------+\\n");\n'
    '    std::printf("  |  # |          N           |      множители       | чтение | вычисл | запись |  всего |\\n");\n'
    '    std::printf("  +----+----------------------+----------------------+--------+--------+--------+--------+\\n");')
LAB2_BORDER_NEW = (
    '    std::printf("  +----+----------------------+----------------------+--------+"\n'
    '                "--------+--------+--------+\\n");\n'
    '    std::printf("  |  # |          N           |      множители       | чтение |"\n'
    '                " вычисл | запись |  всего |\\n");\n'
    '    std::printf("  +----+----------------------+----------------------+--------+"\n'
    '                "--------+--------+--------+\\n");')


def apply(path: Path, pairs, report):
    text = path.read_text(encoding="utf-8")
    for old, new in pairs:
        if old in text:
            text = text.replace(old, new)
        else:
            report.append(f"NOT FOUND in {path.name}: {old[:60]}...")
    path.write_text(text, encoding="utf-8")


def main():
    report = []
    for rel in LAB1:
        p = ROOT / rel
        pairs = list(COMMON)
        if "stdthread" in rel:
            pairs += STD_ONLY
        apply(p, pairs, report)
        text = p.read_text(encoding="utf-8")
        if LAB2_BORDER_OLD in text:
            pass
    for rel, pairs in LAB2.items():
        p = ROOT / rel
        apply(p, pairs + [(LAB2_BORDER_OLD, LAB2_BORDER_NEW)], report)
        text = p.read_text(encoding="utf-8")
        tail = ('    std::printf("  +----+----------------------+----------------------+--------+--------+--------+--------+\\n");\n'
                '    for (const Result& r : res) {')
        # одиночные границы таблицы после цикла
        text = text.replace(
            '    std::printf("  +----+----------------------+----------------------+--------+--------+--------+--------+\\n");\n\n'
            '    std::printf("\\n--- Последовательное выполнение',
            '    std::printf("  +----+----------------------+----------------------+--------+"\n'
            '                "--------+--------+--------+\\n");\n\n'
            '    std::printf("\\n--- Последовательное выполнение')
        p.write_text(text, encoding="utf-8")

    for rel in LAB1 + list(LAB2):
        p = ROOT / rel
        long_lines = [(i, len(l), l) for i, l in enumerate(p.read_text(encoding="utf-8").splitlines(), 1)
                      if len(l) > 88]
        print(rel, "long lines:", len(long_lines))
        for item in long_lines:
            print("   ", item[0], item[1], item[2][:100])
    for r in report:
        print("!!", r)


if __name__ == "__main__":
    main()
