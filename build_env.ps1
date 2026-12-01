# build_env.ps1 -- подключение окружения MSVC (x64).
#
#   . .\build_env.ps1                 # задать переменные в текущей сессии
#   $e = .\build_env.ps1 -OutputEnv   # только вернуть найденные пути
#
# Пути можно задать явно, иначе они определяются автоматически
# (vswhere -> VC\Tools\MSVC, Windows Kits\10\Include).
param(
    [string]$MsvcRoot = "",
    [string]$SdkRoot = "",
    [string]$SdkVersion = "",
    [switch]$OutputEnv
)

# vswhere пишет вывод в UTF-8 при перенаправлении в файл, поэтому читаем
# результат через временный файл: иначе в PowerShell 5.1 путь с не-ASCII
# символами искажается.
function Get-VsInstallPaths {
    $vswhere = "${env:ProgramFiles(x86)}\Microsoft Visual Studio\Installer\vswhere.exe"
    if (-not (Test-Path $vswhere)) { return @() }
    $tmp = [IO.Path]::GetTempFileName()
    cmd /c "`"$vswhere`" -products * -property installationPath > `"$tmp`" 2>nul"
    $lines = Get-Content $tmp -Encoding utf8 -ErrorAction SilentlyContinue
    Remove-Item $tmp -Force -ErrorAction SilentlyContinue
    return @($lines | ForEach-Object { $_.Trim() } | Where-Object { $_ })
}

function Find-MsvcRoot {
    $candidates = @()
    foreach ($p in (Get-VsInstallPaths)) {
        $candidates += (Join-Path $p "VC\Tools\MSVC")
    }
    $candidates += @(
        "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Tools\MSVC",
        "C:\Program Files\Microsoft Visual Studio\2022\Professional\VC\Tools\MSVC",
        "C:\Program Files\Microsoft Visual Studio\2022\Enterprise\VC\Tools\MSVC",
        "C:\Program Files (x86)\Microsoft Visual Studio\2022\Community\VC\Tools\MSVC"
    )
    # общий поиск: <диск>\<каталог>\VC\Tools\MSVC (установка в нестандартный путь)
    foreach ($drive in (Get-PSDrive -PSProvider FileSystem -ErrorAction SilentlyContinue)) {
        $rootDir = $drive.Root
        if (-not (Test-Path $rootDir)) { continue }
        Get-ChildItem $rootDir -Directory -ErrorAction SilentlyContinue |
            ForEach-Object { $candidates += (Join-Path $_.FullName "VC\Tools\MSVC") }
    }
    foreach ($c in $candidates) {
        if (Test-Path $c) {
            $ver = Get-ChildItem $c -Directory -ErrorAction SilentlyContinue |
                   Sort-Object Name -Descending | Select-Object -First 1
            if ($ver) { return (Join-Path $c $ver.Name) }
        }
    }
    throw "Не найден каталог VC\Tools\MSVC. Задайте -MsvcRoot вручную."
}

function Find-SdkRoot {
    foreach ($c in @("C:\Program Files (x86)\Windows Kits\10", "C:\Program Files\Windows Kits\10",
                     "D:\Windows Kits\10")) {
        if (Test-Path (Join-Path $c "Include")) { return $c }
    }
    foreach ($drive in (Get-PSDrive -PSProvider FileSystem -ErrorAction SilentlyContinue)) {
        $cand = Join-Path $drive.Root "Windows Kits\10"
        if (Test-Path (Join-Path $cand "Include")) { return $cand }
    }
    throw "Не найден Windows SDK (Include). Задайте -SdkRoot вручную."
}

if (-not $MsvcRoot) { $MsvcRoot = Find-MsvcRoot }
if (-not $SdkRoot) { $SdkRoot = Find-SdkRoot }
if (-not $SdkVersion) {
    $SdkVersion = (Get-ChildItem (Join-Path $SdkRoot "Include") -Directory |
                   Sort-Object Name -Descending | Select-Object -First 1).Name
}

if ($OutputEnv) {
    [PSCustomObject]@{ MsvcRoot = $MsvcRoot; SdkRoot = $SdkRoot; SdkVersion = $SdkVersion }
    return
}

$env:INCLUDE = "$MsvcRoot\include;$SdkRoot\Include\$SdkVersion\ucrt;" +
               "$SdkRoot\Include\$SdkVersion\shared;$SdkRoot\Include\$SdkVersion\um;" +
               "$SdkRoot\Include\$SdkVersion\winrt;$SdkRoot\Include\$SdkVersion\cppwinrt"
$env:LIB = "$MsvcRoot\lib\x64;$SdkRoot\Lib\$SdkVersion\ucrt\x64;$SdkRoot\Lib\$SdkVersion\um\x64"
$env:PATH = "$MsvcRoot\bin\Hostx64\x64;" + $env:PATH
Write-Host "MSVC environment ready: $MsvcRoot (SDK $SdkVersion)"
