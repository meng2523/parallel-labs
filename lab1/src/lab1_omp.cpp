// =====================================================================
//  Лабораторная работа №3 (п.1).  То же интегрирование методом левых
//  прямоугольников средствами OpenMP:
//      #pragma omp parallel for  с опциями num_threads и reduction.
//  Вариант 8: f(x) = sqrt(x) * exp(-x/2), [2; 10].
//
//  Сборка:  g++ -std=c++17 -O3 -fopenmp lab1_omp.cpp -o lab1_omp
// =====================================================================
#include <omp.h>

#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <thread>
#include <vector>

#ifdef _WIN32
#ifndef NOMINMAX
#define NOMINMAX
#endif
#include <windows.h>
#endif

static const double A = 2.0;
static const double B = 10.0;
static const double I_REF = 1.3882724299127651;

static double f(double x) { return std::sqrt(x) * std::exp(-0.5 * x); }

// Параллельный цикл: reduction(+:sum) накапливает частичные суммы,
// num_threads(t) задаёт число потоков.
static double integrate(long long n, int t, double* ms) {
    const double h = (B - A) / static_cast<double>(n);
    double sum = 0.0;

    const double t0 = omp_get_wtime();
#pragma omp parallel for num_threads(t) reduction(+ : sum) schedule(static)
    for (long long i = 0; i < n; ++i)
        sum += f(A + static_cast<double>(i) * h);
    const double t1 = omp_get_wtime();

    *ms = (t1 - t0) * 1000.0;
    return sum * h;
}

static void refine_eps(double eps, int threads) {
    std::printf("\n  Уточнение по правилу Рунге, eps = %g\n", eps);
    std::printf("  +------------+-------------------+------------------+"
                "-------------------+\n");
    std::printf("  |      n     |       I(n)        | |I(2n)-I(n)|    |"
                "    I уточнённое   |\n");
    std::printf("  +------------+-------------------+------------------+"
                "-------------------+\n");
    long long n = 200;
    double ms = 0.0;
    double cur = integrate(n, threads, &ms);
    for (int it = 0; it < 24; ++it) {
        const long long n2 = n * 2;
        const double next = integrate(n2, threads, &ms);
        const double diff = std::fabs(next - cur);
        std::printf("  | %10lld | %17.12f | %16.3e | %17.12f |\n",
                    n2, next, diff, next + (next - cur));
        if (diff < eps) return;
        cur = next;
        n   = n2;
    }
}

static void print_sep() {
    std::printf("  +---------+--------------+-------------------+--------------+"
                "----------------+\n");
}

static void print_row(int threads, double sec, double value, double base_sec) {
    const double speedup = (sec > 0.0) ? base_sec / sec : 0.0;
    const double eff     = speedup / threads * 100.0;
    std::printf("  | %7d | %12.6f | %17.12f | %12.3f | %12.1f %% |\n",
                threads, sec, value, speedup, eff);
}

int main() {
#ifdef _WIN32
    SetConsoleOutputCP(CP_UTF8);
#endif
    long long n = 0;
    int threads = 0, max_threads = 0;

    std::printf("===============================================================\n");
    std::printf("  ЛР №3. Метод левых прямоугольников (OpenMP)\n");
    std::printf("  f(x) = sqrt(x)*exp(-x/2)  на отрезке [2; 10],  вариант 8\n");
    std::printf("===============================================================\n");
    std::printf("  Введите количество разбиений n: ");
    if (std::scanf("%lld", &n) != 1 || n <= 0) {
        std::fprintf(stderr, "неверное n\n");
        return 1;
    }
    std::printf("  Введите количество потоков для основного вычисления: ");
    if (std::scanf("%d", &threads) != 1 || threads <= 0) {
        std::fprintf(stderr, "неверное число потоков\n");
        return 1;
    }
    std::printf("  Введите максимальное количество потоков для тестирования: ");
    if (std::scanf("%d", &max_threads) != 1 || max_threads < 1) {
        std::fprintf(stderr, "неверное число потоков\n");
        return 1;
    }
    threads     = static_cast<int>(std::min<long long>(threads, n));
    max_threads = static_cast<int>(std::min<long long>(max_threads, n));

    std::printf("\n  n = %lld, h = %.6e, потоков = %d, тест до %d потоков\n",
                n, (B - A) / static_cast<double>(n), threads, max_threads);
    std::printf("  omp_get_num_procs() = %d, omp_get_max_threads() = %d\n",
                omp_get_num_procs(), omp_get_max_threads());

    double ms = 0.0;
    const double value = integrate(n, threads, &ms);
    std::printf("\n  Основное вычисление (%d потоков):\n", threads);
    std::printf("    результат       : %.12f\n", value);
    std::printf("    время           : %.6f с\n", ms / 1000.0);
    std::printf("    эталон          : %.12f\n", I_REF);
    std::printf("    абс. погрешность: %.3e\n", std::fabs(value - I_REF));
    std::printf("    отн. погрешность: %.3e\n", std::fabs(value - I_REF) / I_REF);

    // Для каждой конфигурации выполняется reps запусков, берётся лучшее
    // (минимальное) время: оно меньше всего подвержено влиянию фоновой
    // нагрузки и теплового троттлинга процессора.
    const int reps = 5;
    std::vector<double> best(static_cast<size_t>(max_threads) + 1, 0.0);
    std::vector<double> val(static_cast<size_t>(max_threads) + 1, 0.0);

    integrate(n, 1, &ms);   // прогрев

    std::printf("\n  Тестирование производительности (%d запусков, лучшее время)\n",
                reps);
    print_sep();
    std::printf("  | Потоки  |  Время, с    |     Результат     |  Ускорение   |"
                " Эффективность  |\n");
    print_sep();
    for (int t = 1; t <= max_threads; ++t) {
        std::this_thread::sleep_for(std::chrono::milliseconds(250));
        double mn = 1e300, v = 0.0;
        for (int r = 0; r < reps; ++r) {
            std::this_thread::sleep_for(std::chrono::milliseconds(100));
            v = integrate(n, t, &ms);
            mn = std::min(mn, ms / 1000.0);
        }
        best[static_cast<size_t>(t)] = mn;
        val[static_cast<size_t>(t)]  = v;
    }
    for (int t = 1; t <= max_threads; ++t)
        print_row(t, best[static_cast<size_t>(t)], val[static_cast<size_t>(t)],
                  best[1]);
    print_sep();

    const double t1 = best[1];
    const double tT = best[static_cast<size_t>(threads)];
    std::printf("\n  Итог: однопоточное время %.6f с, %d поток(ов) -- %.6f с\n",
                t1, threads, tT);
    std::printf("        ускорение = %.3f, эффективность = %.1f %%\n",
                t1 / tT, (t1 / tT) / threads * 100.0);
    std::printf("        результат (1 поток)    : %.12f\n", val[1]);
    std::printf("        результат (%d потоков) : %.12f\n", threads, value);
    std::printf("        расхождение            : %.3e\n", std::fabs(val[1] - value));

    std::printf("\n  Достижение заданной точности 10^-2 и 10^-3:\n");
    refine_eps(1e-2, threads);
    refine_eps(1e-3, threads);

    std::printf("\n  Готово.\n");
    return 0;
}
