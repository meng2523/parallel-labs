# run_lab1.ps1 -- повторные прогоны ЛР1 (3 цикла) для устойчивых измерений.
# Каждый цикл: pthread -> std::thread -> OpenMP, перед запуском пауза 4 с
# для снятия теплового троттлинга процессора.
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$runs = Join-Path $root 'runs\lab1'
$bench = Join-Path $root 'lab1\build'
Set-Location $runs

# первый цикл уже выполнен -- переименуем его результаты
foreach ($impl in 'pthread', 'stdthread', 'omp') {
    $src = Join-Path $runs "lab1_${impl}_out.txt"
    $dst = Join-Path $runs "lab1_${impl}_c1_out.txt"
    if ((Test-Path $src) -and -not (Test-Path $dst)) { Move-Item $src $dst }
}

"50000000`n8`n16" | Out-File -Encoding ascii (Join-Path $runs 'input.txt')

foreach ($cycle in 2, 3) {
    foreach ($impl in 'pthread', 'stdthread', 'omp') {
        Start-Sleep -Seconds 4
        $exe = Join-Path $bench "lab1_$impl.exe"
        $out = Join-Path $runs "lab1_${impl}_c$cycle`_out.txt"
        cmd /c "`"$exe`" < input.txt > `"$out`" 2>&1"
        "cycle $cycle $impl done"
    }
}
Get-ChildItem $runs -Filter 'lab1_*_out.txt' | Select-Object Name, Length
