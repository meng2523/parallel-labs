# build.ps1 -- сборка всех программ проекта компилятором MSVC (x64).
#
# Использование:
#   powershell -ExecutionPolicy Bypass -File .\build.ps1
#   powershell -ExecutionPolicy Bypass -File .\build.ps1 -MsvcRoot "D:\...\VC\Tools\MSVC\14.41.34120" `
#                                                        -SdkRoot "D:\Windows Kits\10" -SdkVersion "10.0.26100.0"
param(
    [string]$MsvcRoot = "",
    [string]$SdkRoot = "",
    [string]$SdkVersion = ""
)
$ErrorActionPreference = "Stop"
$Root = $PSScriptRoot

if (-not $MsvcRoot -or -not $SdkRoot -or -not $SdkVersion) {
    $envScript = Join-Path $Root "build_env.ps1"
    $found = & $envScript -MsvcRoot $MsvcRoot -SdkRoot $SdkRoot -SdkVersion $SdkVersion -OutputEnv
    $MsvcRoot = $found.MsvcRoot
    $SdkRoot = $found.SdkRoot
    $SdkVersion = $found.SdkVersion
}

$env:INCLUDE = "$MsvcRoot\include;$SdkRoot\Include\$SdkVersion\ucrt;" +
               "$SdkRoot\Include\$SdkVersion\shared;$SdkRoot\Include\$SdkVersion\um;" +
               "$SdkRoot\Include\$SdkVersion\winrt;$SdkRoot\Include\$SdkVersion\cppwinrt"
$env:LIB = "$MsvcRoot\lib\x64;$SdkRoot\Lib\$SdkVersion\ucrt\x64;$SdkRoot\Lib\$SdkVersion\um\x64"
$env:PATH = "$MsvcRoot\bin\Hostx64\x64;" + $env:PATH

function Build([string]$Dir, [string]$Source, [string]$Exe, [string[]]$Extra) {
    Push-Location (Join-Path $Root $Dir)
    New-Item -ItemType Directory -Force -Path "build" | Out-Null
    $clArgs = @("/nologo", "/std:c++17", "/EHsc", "/O2", "/utf-8")
    $clArgs += $Extra
    $clArgs += @($Source, "/Fe:build\$Exe.exe", "/Fo:build\")
    Write-Host "==> cl $($clArgs -join ' ')"
    & cl.exe @clArgs
    if ($LASTEXITCODE -ne 0) { Pop-Location; throw "ошибка сборки $Source" }
    Pop-Location
}

Build "lab1" "src\lab1_pthread.cpp" "lab1_pthread" @("/I", "..\compat")
Build "lab1" "src\lab1_stdthread.cpp" "lab1_stdthread" @("/I", "..\compat")
Build "lab1" "src\lab1_omp.cpp" "lab1_omp" @("/openmp")
Build "lab2" "src\lab2_pthread.cpp" "lab2_pthread" @("/I", "..\compat")
Build "lab2" "src\lab2_omp.cpp" "lab2_omp" @("/openmp")

Write-Host "Сборка завершена: lab1\build, lab2\build"
