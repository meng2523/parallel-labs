// =====================================================================
//  Лабораторная работа №2.  Модель делегирования "мд1":
//  управляющий поток (менеджер) создаёт исполнителя (поток) под каждую
//  задачу; у каждого исполнителя СВОЙ файл результатов; общий журнал
//  защищён мьютексом, о завершении задач менеджер узнаёт по условной
//  переменной и через pthread_join.
//
//  Тип задачи "рм" -- разложение числа на простые множители.
//  Исходные данные: число.  Результат: последовательность чисел.
//
//  Сборка (Linux):  g++ -std=c++17 -O2 -pthread lab2_pthread.cpp -o lab2_pthread
//  Сборка (Windows, MSVC): build.ps1
//
//  Ключи командной строки:
//    --tasks <file>        файл исходных данных (по одному числу в строке)
//    --out <dir>           каталог для файлов результатов
//    --read-delay <ms>     имитация задержки чтения исходных данных
//    --compute-delay <ms>  имитация медленного вычислителя
//    --write-delay <ms>    имитация задержки записи одной порции данных
//    --unbuffered          писать результаты без буферизации (по множителю)
//    --no-monitor          не создавать поток-наблюдатель
// =====================================================================
#include <pthread.h>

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

// ---------------------------------------------------------------------
//  Параметры моделирования
// ---------------------------------------------------------------------
struct Params {
    std::string tasks_file = "data/tasks_s1.txt";
    std::string out_dir    = "out";
    int  read_delay        = 0;      // мс
    int  compute_delay     = 0;      // мс
    int  write_delay       = 0;      // мс
    bool buffered          = true;
    bool monitor           = true;
};

static Params P;

// ---------------------------------------------------------------------
//  Общие данные потоков (структуры данных взаимодействия)
// ---------------------------------------------------------------------
struct Job {                     // задание для одного исполнителя
    int                id;
    unsigned long long value;
};

struct Result {                  // возвращается исполнителем менеджеру
    int                id;
    unsigned long long value;
    std::vector<unsigned long long> factors;
    double t_read, t_compute, t_write, t_total;   // мс
    bool   ok;
};

static pthread_mutex_t g_mutex = PTHREAD_MUTEX_INITIALIZER;
static pthread_cond_t  g_cond  = PTHREAD_COND_INITIALIZER;
static int      g_done  = 0;       // сколько задач завершено
static int      g_total = 0;       // всего задач
static double   g_t0    = 0.0;     // момент старта, мс
static std::FILE* g_log = nullptr; // общий файл журнала

// ---------------------------------------------------------------------
//  Вспомогательные функции
// ---------------------------------------------------------------------
static double now_ms() {
    using namespace std::chrono;
    return duration<double, std::milli>(steady_clock::now().time_since_epoch()).count();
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

// Запись строки в общий журнал: критическая секция + дублирование в файл.
static void log_msg(const char* fmt, ...) {
    char buf[1024];
    va_list ap;
    va_start(ap, fmt);
    std::vsnprintf(buf, sizeof(buf), fmt, ap);
    va_end(ap);

    pthread_mutex_lock(&g_mutex);
    const double t = (now_ms() - g_t0) / 1000.0;
    std::printf("[%6.3f] %s\n", t, buf);
    if (g_log != nullptr) std::fprintf(g_log, "[%6.3f] %s\n", t, buf);
    std::fflush(stdout);
    pthread_mutex_unlock(&g_mutex);
}

// ---------------------------------------------------------------------
//  Разложение на простые множители (задача "рм")
// ---------------------------------------------------------------------
static void factorize(unsigned long long n, std::vector<unsigned long long>& out) {
    if (n == 0) { out.push_back(0); return; }
    for (unsigned long long d = 2; d <= n / d; d += (d == 2 ? 1 : 2)) {
        while (n % d == 0) { out.push_back(d); n /= d; }
    }
    if (n > 1) out.push_back(n);
}

// ---------------------------------------------------------------------
//  Запись результата в СВОЙ файл исполнителя
// ---------------------------------------------------------------------
static bool write_result(const std::string& path, const Result& r, bool buffered,
                         int write_delay) {
    std::FILE* f = std::fopen(path.c_str(), "w");
    if (f == nullptr) return false;

    if (buffered) {
        // Буферизация: результат формируется в памяти и записывается одной порцией.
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
        sleep_ms(write_delay);            // одна задержка на всю порцию
    } else {
        // Без буферизации: каждая порция данных пишется отдельно.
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

// ---------------------------------------------------------------------
//  Исполнитель: поток на одну задачу
// ---------------------------------------------------------------------
static void* worker(void* arg) {
    Job* job = static_cast<Job*>(arg);
    Result* r = new Result();
    r->id = job->id;
    r->value = job->value;
    r->ok = true;

    const double t0 = now_ms();

    // 1. Чтение исходных данных (имитация обмена с внешним источником).
    sleep_ms(P.read_delay);
    r->t_read = now_ms() - t0;

    // 2. Разложение на простые множители (имитация скорости исполнителя).
    const double t1 = now_ms();
    sleep_ms(P.compute_delay);
    factorize(r->value, r->factors);
    r->t_compute = now_ms() - t1;

    // 3. Запись результата в собственный файл.
    const double t2 = now_ms();
    char path[512];
    std::snprintf(path, sizeof(path), "%s/result_%02d.txt", P.out_dir.c_str(), r->id);
    r->ok = write_result(path, *r, P.buffered, P.write_delay);
    r->t_write = now_ms() - t2;
    r->t_total = now_ms() - t0;

    if (r->ok) {
        log_msg("исполнитель #%d: результат -> %s (%zu множителей, %.1f мс)",
                r->id, path, r->factors.size(), r->t_total);
    } else {
        log_msg("исполнитель #%d: ОШИБКА записи %s", r->id, path);
    }

    // 4. Отметка о завершении в общей структуре (критическая секция + cond).
    pthread_mutex_lock(&g_mutex);
    ++g_done;
    pthread_cond_signal(&g_cond);
    pthread_mutex_unlock(&g_mutex);

    delete job;
    return r;
}

// ---------------------------------------------------------------------
//  Поток-наблюдатель: следит за ходом выполнения через условную переменную
// ---------------------------------------------------------------------
static void* monitor(void*) {
    pthread_mutex_lock(&g_mutex);
    while (g_done < g_total) {
        pthread_cond_wait(&g_cond, &g_mutex);
        const double t = (now_ms() - g_t0) / 1000.0;
        std::printf("[%6.3f] наблюдатель: завершено %d из %d задач\n", t,
                    g_done, g_total);
        std::fflush(stdout);
    }
    pthread_mutex_unlock(&g_mutex);
    return nullptr;
}

// ---------------------------------------------------------------------
//  Чтение файла заданий
// ---------------------------------------------------------------------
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

// ---------------------------------------------------------------------
//  Последовательный прогон (базовая линия для расчёта ускорения)
// ---------------------------------------------------------------------
static double run_sequential(const std::vector<unsigned long long>& tasks,
                             const std::string& out_dir) {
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
                      out_dir.c_str(), r.id);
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
        else if (a == "--unbuffered")                P.buffered = false;
        else if (a == "--buffered")                  P.buffered = true;
        else if (a == "--no-monitor")                P.monitor = false;
        else { std::fprintf(stderr, "неизвестный ключ: %s\n", a.c_str()); return 1; }
    }

    const std::vector<unsigned long long> tasks = read_tasks(P.tasks_file);
    if (tasks.empty()) { std::fprintf(stderr, "список задач пуст\n"); return 1; }
    make_dirs(P.out_dir);

    char log_path[512];
    std::snprintf(log_path, sizeof(log_path), "%s/log.txt", P.out_dir.c_str());
    g_log = std::fopen(log_path, "w");

    std::printf("===============================================================\n");
    std::printf("  ЛР №2. Модель делегирования «мд1» (POSIX threads)\n");
    std::printf("  Задача «рм»: разложение числа на простые множители\n");
    std::printf("===============================================================\n");
    std::printf("  файл заданий : %s (%zu задач)\n", P.tasks_file.c_str(),
                tasks.size());
    std::printf("  каталог      : %s\n", P.out_dir.c_str());
    std::printf("  задержки, мс : чтение %d, вычисление %d, запись %d\n",
                P.read_delay, P.compute_delay, P.write_delay);
    std::printf("  буферизация  : %s, наблюдатель: %s\n\n",
                P.buffered ? "включена" : "выключена",
                P.monitor ? "есть" : "нет");

    g_total = static_cast<int>(tasks.size());
    g_done  = 0;
    g_t0    = now_ms();

    // --- Параллельный запуск: исполнитель на каждую задачу --------------
    std::printf("--- Параллельное выполнение (исполнитель на задачу) ---\n");
    std::vector<pthread_t> tids(static_cast<size_t>(g_total));
    pthread_t mon_tid{};
    const bool use_monitor = P.monitor;

    if (use_monitor) pthread_create(&mon_tid, nullptr, monitor, nullptr);

    for (int i = 0; i < g_total; ++i) {
        Job* job = new Job();
        job->id = i + 1;
        job->value = tasks[static_cast<size_t>(i)];
        log_msg("менеджер: создан исполнитель #%d для N = %llu", job->id, job->value);
        if (pthread_create(&tids[static_cast<size_t>(i)], nullptr, worker, job) != 0) {
            std::fprintf(stderr, "ошибка создания потока\n");
            delete job;
            return 1;
        }
    }

    // --- Ожидание завершения: join + возвращённые значения --------------
    std::vector<Result*> results(static_cast<size_t>(g_total), nullptr);
    for (int i = 0; i < g_total; ++i) {
        void* ret = nullptr;
        pthread_join(tids[static_cast<size_t>(i)], &ret);
        results[static_cast<size_t>(i)] = static_cast<Result*>(ret);
    }
    const double t_parallel = now_ms() - g_t0;
    if (use_monitor) pthread_join(mon_tid, nullptr);

    // --- Таблица результатов -------------------------------------------
    std::printf("\n--- Результаты (параллельный вариант) ---\n");
    std::printf("  +----+----------------------+----------------------+--------+"
                "--------+--------+--------+\n");
    std::printf("  |  # |          N           |      множители       | чтение |"
                " вычисл | запись |  всего |\n");
    std::printf("  +----+----------------------+----------------------+--------+"
                "--------+--------+--------+\n");
    for (Result* r : results) {
        if (r == nullptr) continue;
        std::string fac;
        for (size_t k = 0; k < r->factors.size(); ++k) {
            if (k) fac += "*";
            fac += std::to_string(r->factors[k]);
            if (fac.size() > 18) { fac = fac.substr(0, 16) + ".."; break; }
        }
        std::printf("  | %2d | %20llu | %-20s | %6.1f | %6.1f | %6.1f | %6.1f |\n",
                    r->id, r->value, fac.c_str(),
                    r->t_read, r->t_compute, r->t_write, r->t_total);
    }
    std::printf("  +----+----------------------+----------------------+--------+"
                "--------+--------+--------+\n");

    // --- Последовательный прогон (базовая линия) ------------------------
    std::printf("\n--- Последовательное выполнение (базовая линия) ---\n");
    const double t_seq = run_sequential(tasks, P.out_dir);

    const double speedup = (t_parallel > 0.0) ? t_seq / t_parallel : 0.0;
    const double eff     = speedup / g_total * 100.0;
    std::printf("\n  ИТОГО:\n");
    std::printf("    параллельно     : %.1f мс\n", t_parallel);
    std::printf("    последовательно : %.1f мс\n", t_seq);
    std::printf("    ускорение       : %.3f\n", speedup);
    std::printf("    эффективность   : %.1f %% (исполнителей: %d)\n", eff, g_total);
    std::printf("    журнал          : %s\n", log_path);

    // --- Проверка корректности файлов результатов -----------------------
    int files_ok = 0;
    for (int i = 0; i < g_total; ++i) {
        char path[512];
        std::snprintf(path, sizeof(path), "%s/result_%02d.txt",
                      P.out_dir.c_str(), i + 1);
        std::FILE* f = std::fopen(path, "r");
        if (f != nullptr) { ++files_ok; std::fclose(f); }
    }
    std::printf("    файлов результатов создано: %d из %d\n", files_ok, g_total);

    for (Result* r : results) delete r;
    if (g_log != nullptr) std::fclose(g_log);
#ifdef _WIN32
    timeEndPeriod(1);
#endif
    return 0;
}
