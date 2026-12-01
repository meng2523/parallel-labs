# Параллельное программирование — лабораторные работы № 1–3 (вариант 8)

Учебный проект к циклу лабораторных работ по дисциплине «Параллельное
программирование». Вариант 8:

* функция `f(x) = sqrt(x) * exp(-x/2)` на отрезке `[2; 10]`;
* метод численного интегрирования — левых прямоугольников;
* точность `ε = 10^-2` и `ε = 10^-3`;
* модель взаимодействия потоков — «мд1» (делегирование);
* тип задачи — «рм» (разложение числа на простые множители).

## Отчёты

Отчётность подготовлена в двух видах (содержимое одно и то же):

* три отдельных документа — по одному на каждую работу:
  `report/Отчет_ЛР1_Численное_интегрирование.docx`,
  `report/Отчет_ЛР2_Модель_делегирования.docx`,
  `report/Отчет_ЛР3_OpenMP.docx`;
* сводный отчёт по всему циклу:
  `report/Отчет_ЛР1-3_Параллельное_программирование.docx`.

Каждый документ самодостаточен: титульный лист, содержание, введение
(вариант, платформа, методика измерений), разделы работы и приложение со
сборкой; нумерация рисунков и таблиц в каждом документе начинается с 1.

## Публикация на GitHub

Локальный репозиторий уже создан (ветка `main`, первый коммит, файл
`.gitignore`). Осталось создать пустой репозиторий на GitHub и отправить туда
код.

1. На сайте github.com: **New repository**, имя `parallel-labs`, тип Public,
   **без** README, .gitignore и лицензии (они уже есть локально).
2. В каталоге проекта выполнить команды (`git` входит в состав Visual Studio):

   ```powershell
   # путь к git из Visual Studio (если Git for Windows не установлен)
   $git = "D:\程序根目录\Common7\IDE\CommonExtensions\Microsoft\TeamFoundation\Team Explorer\Git\cmd\git.exe"

   & $git remote add origin https://github.com/<логин>/parallel-labs.git
   & $git branch -M main
   & $git push -u origin main
   ```

   Если установлен Git for Windows, используется обычный `git ...`.
3. Перед публикацией имеет смысл указать своё имя в коммите:

   ```powershell
   git config user.name "Имя Фамилия"
   git config user.email "you@example.com"
   git commit --amend --reset-author --no-edit
   ```
4. Адрес репозитория задан в файле `tools/repo_config.py`
   (`REPO_URL = "https://github.com/meng2523/parallel-labs"`) и подставляется
   во все отчёты. Если репозиторий переедет, измените строку и пересоберите
   отчёты:

   ```powershell
   python tools/build_report.py   # сводный отчёт
   python tools/build_three.py    # три отдельных отчёта
   ```

## О статистике языков на GitHub

Решение лабораторных работ — это C++: `lab1/src/*.cpp`, `lab2/src/*.cpp` и
`compat/pthread.h`. Каталог `tools/` содержит вспомогательные скрипты на
Python, которые строят графики, диаграммы и собирают отчёты (matplotlib в
окружении отсутствовал, поэтому рисунки рисуются средствами Pillow). Чтобы
GitHub не учитывал эти скрипты в статистике языков, в `.gitattributes` для
них задано `linguist-detectable=false`; готовые отчёты и данные помечены как
документация.

## Состав проекта

```
compat/pthread.h             POSIX-слой для сборки pthread-программ в MSVC
lab1/src/lab1_pthread.cpp    ЛР1: интегрирование на POSIX threads
lab1/src/lab1_stdthread.cpp  ЛР1: интегрирование на std::thread
lab1/src/lab1_omp.cpp        ЛР1/ЛР3: интегрирование на OpenMP
lab2/src/lab2_pthread.cpp    ЛР2: модель «мд1» на POSIX threads
lab2/src/lab2_omp.cpp        ЛР2/ЛР3: модель «мд1» на OpenMP
lab2/data/tasks_s1.txt       задания ситуации 1 (однородные)
lab2/data/tasks_s2.txt       задания ситуации 2 (одна тяжёлая задача)
lab2/data/tasks_s3.txt       задания ситуации 3 (много множителей)
lab2/out/                    файлы результатов и журналы (создаются программой)
tools/                       скрипты измерений, графиков и сборки отчёта
report/                      отчёт DOCX, рисунки, data.json
build.ps1                    сборка всего проекта (MSVC)
build_env.ps1                подключение окружения MSVC
Makefile                     сборка всего проекта (g++)
```

## Сборка

Linux (g++ 9+):

```bash
make all
```

Windows (Visual Studio 2022, MSVC):

```powershell
powershell -ExecutionPolicy Bypass -File .\build.ps1
```

Скрипт `build.ps1` подключает окружение MSVC через `build_env.ps1` (путь к
`VC\Tools\MSVC` и Windows SDK можно задать параметрами) и собирает пять
программ в `lab1\build` и `lab2\build`.

## Запуск

### ЛР1 — интегрирование

```
lab1_pthread.exe
lab1_stdthread.exe
lab1_omp.exe
```

Программа запрашивает `n` (число разбиений), `T` (число потоков для расчёта)
и `Tmax` (максимальное число потоков для теста). Пример: `50000000`, `8`, `16`.

### ЛР2 — модель делегирования

```
lab2_pthread.exe --tasks data\tasks_s1.txt --out out\s1 ^
                 --read-delay 40 --compute-delay 20 --write-delay 10

lab2_pthread.exe --tasks data\tasks_s2.txt --out out\s2 ^
                 --read-delay 10 --compute-delay 5 --write-delay 5

lab2_pthread.exe --tasks data\tasks_s3.txt --out out\s3b --write-delay 8 --buffered
lab2_pthread.exe --tasks data\tasks_s3.txt --out out\s3u --write-delay 8 --unbuffered

lab2_omp.exe --tasks data\tasks_s1.txt --out out\s1_omp --threads 10
```

Ключи: `--tasks` — файл заданий (по одному числу в строке), `--out` — каталог
результатов, `--read-delay` / `--compute-delay` / `--write-delay` — имитируемые
задержки этапов (мс), `--buffered` / `--unbuffered` — режим записи,
`--no-monitor` — без потока-наблюдателя, `--threads` — число потоков OpenMP.

## Результаты (AMD Ryzen 9 7940HX, 16 ядер / 32 потока, MSVC 19.41)

| Работа | Показатель |
|---|---|
| ЛР1, n = 5·10^7 | 1 поток — 0,1698 с; 8 потоков — 0,0397 с (S = 4,27); 16 потоков — 0,0209 с (S = 8,11; E = 50,7 %) |
| ЛР2, ситуация 1 | 10 задач: 76,1 мс против 731,7 мс последовательно (S = 9,61) |
| ЛР2, ситуация 2 | 8 задач, одна тяжёлая: 176,4 мс против 332,9 мс (S = 1,89) |
| ЛР2, ситуация 3 | буферизация: 24,6 мс; без буферизации: 171,0 мс |

Точность интегрирования: `I = 1,388272469829` при эталоне `1,388272429913`
(абсолютная погрешность `3,99·10^-8`).

## Замечание о POSIX-слое

Исходные тексты pthread-программ написаны на стандартном POSIX API
(`#include <pthread.h>`, `pthread_create`, `pthread_join`, `pthread_mutex_*`,
`pthread_cond_*`). В Linux они собираются с системным `<pthread.h>`
и флагом `-pthread`. В MSVC реализации POSIX threads нет, поэтому только для
сборки под Windows в путь поиска заголовков добавляется каталог `compat`,
содержащий тонкий слой совместимости над Win32 (критические секции SRW,
`CreateThread`, условные переменные). Сам код программ при этом не меняется.
