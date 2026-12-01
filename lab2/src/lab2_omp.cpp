// =====================================================================
//  Лабораторная работа №3 (п.2).  Та же модель делегирования "мд1"
//  (задача "рм" -- разложение на простые множители), но синхронизация
//  выполнена ТОЛЬКО средствами стандарта OpenMP:
//      #pragma omp parallel for schedule(dynamic) num_threads(N)
//      #pragma omp critical  -- общий журнал и счётчик завершённых задач
//      #pragma omp atomic    -- счётчик
//      omp_get_wtime()       -- измерение времени
//
//  Сборка:  g++ -std=c++17 -O2 -fopenmp lab2_omp.cpp -o lab2_omp
//  Ключи командной строки -- те же, что и в pthread-версии.
// =====================================================================
#include <omp.h>

#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdarg>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <thread>
#include <vector>

#ifdef _WIN32
#ifndef NOMINMAX
#define NOMINMAX
#endif
#include <windows.h>
#include <direct.h>
#include <mmsystem.h>
#pragma comment(lib, "winmm.lib")
#else
#include <sys/stat.h>
#include <sys/types.h>
#endif

struct Params {
    std::string tasks_file = "data/tasks_s1.txt";
    std::string out_dir    = "out";
    int  read_delay        = 0;
    int  compute_delay     = 0;
    int  write_delay       = 0;
    bool buffered          = true;
    int  threads           = 0;      // 0 -- по числу задач
};

static Params P;

struct Result {
    int                id;
    unsigned long long value;
    std::vector<unsigned long long> factors;
    double t_read, t_compute, t_write, t_total;
    bool   ok;
};

static double g_t0   = 0.0;
static int    g_done = 0;
static int    g_total = 0;
static std::FILE* g_log = nullptr;

static double now_ms() {
    return omp_get_wtime() * 1000.0;
}

static void sleep_ms(int ms) {
    if (ms > 0) std::this_thread::sleep_for(std::chrono::milliseconds(ms));
}

static void make_dir(const std::string& d) {
#ifdef _WIN32
    _mkdir(d.c_str());
#else
    mkdir(d.c_str(), 0777);
#endif
}

// Создаёт каталог вместе со всеми родительскими каталогами.
static void make_dirs(const std::string& path) {
    std::string cur;
    for (size_t i = 0; i < path.size(); ++i) {
        cur += path[i];
        if (path[i] == '/' || path[i] == '\\') {
            const std::string parent = cur.substr(0, cur.size() - 1);
            if (parent.size() > 1) make_dir(parent);
        }
    }
    if (cur.size() > 1) make_dir(cur);
}

// Общий журнал: критическая секция OpenMP.
static void log_msg(const char* fmt, ...) {
    char buf[1024];
    va_list ap;
    va_start(ap, fmt);
    std::vsnprintf(buf, sizeof(buf), fmt, ap);
    va_end(ap);

    const double t = (now_ms() - g_t0) / 1000.0;
#pragma omp critical(log_section)
    {
        std::printf("[%6.3f] %s\n", t, buf);
        if (g_log != nullptr) std::fprintf(g_log, "[%6.3f] %s\n", t, buf);
        std::fflush(stdout);
    }
}

static void factorize(unsigned long long n, std::vector<unsigned long long>& out) {
    if (n == 0) { out.push_back(0); return; }
    for (unsigned long long d = 2; d <= n / d; d += (d == 2 ? 1 : 2)) {
        while (n % d == 0) { out.push_back(d); n /= d; }
    }
    if (n > 1) out.push_back(n);
}

static bool write_result(const std::string& path, const Result& r, bool buffered,
                         int write_delay) {
    std::FILE* f = std::fopen(path.c_str(), "w");
    if (f == nullptr) return false;

    if (buffered) {
        std::string buf;
        buf += "Задача #" + std::to_string(r.id) + "\n";
        buf += "Исходные данные: " + std::to_string(r.value) + "\n";
        buf += "Результат (простые множители):";
        for (unsigned long long p : r.factors) buf += " " + std::to_string(p);
        buf += "\nКоличество множителей: " + std::to_string(r.factors.size()) + "\n";
        buf += "Время, мс: чтение " + std::to_string(r.t_read).substr(0, 5) +
               ", вычисление " + std::to_string(r.t_compute).substr(0, 5) +
               ", запись " + std::to_string(r.t_write).substr(0, 5) + "\n";
        std::fwrite(buf.data(), 1, buf.size(), f);
        std::fflush(f);
        sleep_ms(write_delay);
    } else {
        std::fprintf(f, "Задача #%d, N = %llu\n", r.id, r.value);
        std::fflush(f);
        sleep_ms(write_delay);
        for (unsigned long long p : r.factors) {
            std::fprintf(f, "%llu\n", p);
            std::fflush(f);
            sleep_ms(write_delay);
        }
    }
    std::fclose(f);
    return true;
}

// Один исполнитель -- одна итерация параллельного цикла.
static void run_task(Result& r) {
    const double t0 = now_ms();

    sleep_ms(P.read_delay);
    r.t_read = now_ms() - t0;

    const double t1 = now_ms();
    sleep_ms(P.compute_delay);
    factorize(r.value, r.factors);
    r.t_compute = now_ms() - t1;

    const double t2 = now_ms();
    char path[512];
    std::snprintf(path, sizeof(path), "%s/result_%02d.txt", P.out_dir.c_str(), r.id);
    r.ok = write_result(path, r, P.buffered, P.write_delay);
    r.t_write = now_ms() - t2;
    r.t_total = now_ms() - t0;

    if (r.ok) {
        log_msg("исполнитель #%d: результат -> %s (%zu множителей, %.1f мс)",
                r.id, path, r.factors.size(), r.t_total);
    } else {
        log_msg("исполнитель #%d: ОШИБКА записи %s", r.id, path);
    }

    int done_now = 0;
#pragma omp critical(log_section)
    {
        done_now = ++g_done;
        if (done_now < g_total) {
            std::printf("[%6.3f] наблюдатель: завершено %d из %d задач\n",
                        (now_ms() - g_t0) / 1000.0, done_now, g_total);
            std::fflush(stdout);
        }
    }
}

static std::vector<unsigned long long> read_tasks(const std::string& path) {
    std::vector<unsigned long long> v;
    std::FILE* f = std::fopen(path.c_str(), "r");
    if (f == nullptr) {
        std::fprintf(stderr, "не удалось открыть файл заданий: %s\n", path.c_str());
        std::exit(1);
    }
    char line[256];
    while (std::fgets(line, sizeof(line), f) != nullptr) {
        if (line[0] == '#' || line[0] == '\n' || line[0] == '\r') continue;
        unsigned long long x = std::strtoull(line, nullptr, 10);
        if (x > 1) v.push_back(x);
    }
    std::fclose(f);
    return v;
}

static double run_sequential(const std::vector<unsigned long long>& tasks) {
    const double t0 = now_ms();
    for (size_t i = 0; i < tasks.size(); ++i) {
        Result r;
        r.id = static_cast<int>(i) + 1;
        r.value = tasks[i];
        const double a = now_ms();
        sleep_ms(P.read_delay);
        r.t_read = now_ms() - a;
        const double b = now_ms();
        sleep_ms(P.compute_delay);
        factorize(r.value, r.factors);
        r.t_compute = now_ms() - b;
        const double c = now_ms();
        char path[512];
        std::snprintf(path, sizeof(path), "%s/seq_result_%02d.txt",
                      P.out_dir.c_str(), r.id);
        write_result(path, r, P.buffered, P.write_delay);
        r.t_write = now_ms() - c;
    }
    return now_ms() - t0;
}

int main(int argc, char** argv) {
#ifdef _WIN32
    SetConsoleOutputCP(CP_UTF8);
    timeBeginPeriod(1);      // точность Sleep(1 мс) для имитации задержек
#endif
    for (int i = 1; i < argc; ++i) {
        const std::string a = argv[i];
        auto next = [&](int& dst) { if (i + 1 < argc) dst = std::atoi(argv[++i]); };
        if (a == "--tasks" && i + 1 < argc)          P.tasks_file = argv[++i];
        else if (a == "--out" && i + 1 < argc)       P.out_dir = argv[++i];
        else if (a == "--read-delay")                next(P.read_delay);
        else if (a == "--compute-delay")             next(P.compute_delay);
        else if (a == "--write-delay")               next(P.write_delay);
        else if (a == "--threads")                   next(P.threads);
        else if (a == "--unbuffered")                P.buffered = false;
        else if (a == "--buffered")                  P.buffered = true;
        else { std::fprintf(stderr, "неизвестный ключ: %s\n", a.c_str()); return 1; }
    }

    const std::vector<unsigned long long> tasks = read_tasks(P.tasks_file);
    if (tasks.empty()) { std::fprintf(stderr, "список задач пуст\n"); return 1; }
    make_dirs(P.out_dir);

    g_total = static_cast<int>(tasks.size());
    if (P.threads <= 0) P.threads = g_total;

    char log_path[512];
    std::snprintf(log_path, sizeof(log_path), "%s/log.txt", P.out_dir.c_str());
    g_log = std::fopen(log_path, "w");

    std::printf("===============================================================\n");
    std::printf("  ЛР №3. Модель «мд1» средствами OpenMP\n");
    std::printf("  Задача «рм»: разложение числа на простые множители\n");
    std::printf("===============================================================\n");
    std::printf("  файл заданий : %s (%zu задач)\n", P.tasks_file.c_str(),
                tasks.size());
    std::printf("  каталог      : %s\n", P.out_dir.c_str());
    std::printf("  задержки, мс : чтение %d, вычисление %d, запись %d\n",
                P.read_delay, P.compute_delay, P.write_delay);
    std::printf("  буферизация  : %s, потоков: %d\n\n",
                P.buffered ? "включена" : "выключена", P.threads);

    std::vector<Result> res(tasks.size());
    for (size_t i = 0; i < tasks.size(); ++i) {
        res[i].id = static_cast<int>(i) + 1;
        res[i].value = tasks[i];
        res[i].ok = false;
    }

    std::printf("--- Параллельное выполнение (omp parallel for) ---\n");
    g_done = 0;
    g_t0 = now_ms();
#pragma omp parallel for schedule(dynamic) num_threads(P.threads)
    for (int i = 0; i < g_total; ++i)
        run_task(res[static_cast<size_t>(i)]);
    const double t_parallel = now_ms() - g_t0;

    std::printf("\n--- Результаты (параллельный вариант) ---\n");
    std::printf("  +----+----------------------+----------------------+--------+"
                "--------+--------+--------+\n");
    std::printf("  |  # |          N           |      множители       | чтение |"
                " вычисл | запись |  всего |\n");
    std::printf("  +----+----------------------+----------------------+--------+"
                "--------+--------+--------+\n");
    for (const Result& r : res) {
        std::string fac;
        for (size_t k = 0; k < r.factors.size(); ++k) {
            if (k) fac += "*";
            fac += std::to_string(r.factors[k]);
            if (fac.size() > 18) { fac = fac.substr(0, 16) + ".."; break; }
        }
        std::printf("  | %2d | %20llu | %-20s | %6.1f | %6.1f | %6.1f | %6.1f |\n",
                    r.id, r.value, fac.c_str(), r.t_read, r.t_compute,
                    r.t_write, r.t_total);
    }
    std::printf("  +----+----------------------+----------------------+--------+"
                "--------+--------+--------+\n");

    std::printf("\n--- Последовательное выполнение (базовая линия) ---\n");
    const double t_seq = run_sequential(tasks);

    const double speedup = (t_parallel > 0.0) ? t_seq / t_parallel : 0.0;
    const double eff     = speedup / P.threads * 100.0;
    std::printf("\n  ИТОГО:\n");
    std::printf("    параллельно     : %.1f мс\n", t_parallel);
    std::printf("    последовательно : %.1f мс\n", t_seq);
    std::printf("    ускорение       : %.3f\n", speedup);
    std::printf("    эффективность   : %.1f %% (потоков: %d)\n", eff, P.threads);
    std::printf("    журнал          : %s\n", log_path);

    int files_ok = 0;
    for (int i = 0; i < g_total; ++i) {
        char path[512];
        std::snprintf(path, sizeof(path), "%s/result_%02d.txt",
                      P.out_dir.c_str(), i + 1);
        std::FILE* f = std::fopen(path, "r");
        if (f != nullptr) { ++files_ok; std::fclose(f); }
    }
    std::printf("    файлов результатов создано: %d из %d\n", files_ok, g_total);

    if (g_log != nullptr) std::fclose(g_log);
#ifdef _WIN32
    timeEndPeriod(1);
#endif
    return 0;
}
