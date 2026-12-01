# publish.ps1 -- подготовка и отправка репозитория на GitHub.
#
# Пример:
#   powershell -ExecutionPolicy Bypass -File .\tools\publish.ps1 `
#       -Login mylogin -Name "Ivan Ivanov" -Email "ivan@example.com"
#
# Ключ -NoPush позволяет выполнить все шаги, кроме самой отправки.
param(
    [Parameter(Mandatory = $true)][string]$Login,
    [Parameter(Mandatory = $true)][string]$Name,
    [Parameter(Mandatory = $true)][string]$Email,
    [string]$RepoName = "parallel-labs",
    [switch]$NoPush
)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

function Find-Git {
    $cmd = Get-Command git -ErrorAction SilentlyContinue
    if ($cmd) { return $cmd.Source }
    $level1 = @()
    foreach ($drive in (Get-PSDrive -PSProvider FileSystem -ErrorAction SilentlyContinue)) {
        if (-not (Test-Path $drive.Root)) { continue }
        $level1 += Get-ChildItem $drive.Root -Directory -ErrorAction SilentlyContinue
    }
    $rel = "Common7\IDE\CommonExtensions\Microsoft\TeamFoundation\Team Explorer\Git\cmd\git.exe"
    $alt = "Git\cmd\git.exe"
    $alt2 = "Git\bin\git.exe"
    foreach ($dir in $level1) {
        foreach ($r in @($rel, $alt, $alt2)) {
            $p = Join-Path $dir.FullName $r
            if (Test-Path $p) { return $p }
        }
    }
    foreach ($p in @("C:\Program Files\Git\cmd\git.exe", "C:\Program Files (x86)\Git\cmd\git.exe")) {
        if (Test-Path $p) { return $p }
    }
    throw "git.exe not found. Install Git for Windows: https://git-scm.com/download/win"
}

$git = Find-Git
Write-Host "git: $git"

# --- проверяем, что это репозиторий
$null = & $git rev-parse --is-inside-work-tree 2>$null
if ($LASTEXITCODE -ne 0) { throw "Current directory is not a git repository: $root" }

# --- 1. имя и адрес автора коммита
& $git config user.name $Name
& $git config user.email $Email
Write-Host "author: $Name <$Email>"

# --- 2. TLS: путь к git может содержать не-ASCII символы (например, «程序根目录»),
#     и тогда schannel не может открыть ca-bundle.crt (Unknown error 123).
#     Бэкенд openssl читает тот же файл без проблем.
& $git config http.sslBackend openssl
Write-Host "http.sslBackend = openssl"

# --- 3. переписываем автора уже сделанного коммита
$null = & $git rev-parse --verify HEAD 2>$null
if ($LASTEXITCODE -eq 0) {
    & $git commit --amend --reset-author --no-edit | Out-Null
    Write-Host "existing commit author updated"
}

# --- 4. remote origin
$url = "https://github.com/$Login/$RepoName.git"
$existing = & $git remote 2>$null
if ($existing -contains "origin") {
    & $git remote set-url origin $url
    Write-Host "remote origin updated: $url"
} else {
    & $git remote add origin $url
    Write-Host "remote origin added: $url"
}

# --- 5. ветка main
& $git branch -M main
Write-Host "branch: main"

# --- 6. отправка
if ($NoPush) {
    Write-Host "-NoPush: push skipped"
} else {
    Write-Host ""
    Write-Host "Push will ask for credentials:"
    Write-Host "  Username: your GitHub login ($Login)"
    Write-Host "  Password: Personal Access Token (NOT the account password)"
    Write-Host "  Token: GitHub -> Settings -> Developer settings -> Personal access tokens -> Tokens (classic)"
    Write-Host ""
    & $git push -u origin main
    if ($LASTEXITCODE -ne 0) {
        throw "push failed (network, credentials or the repository does not exist)"
    }
}

Write-Host ""
Write-Host "Repository status:"
& $git -c core.pager=cat log --oneline -1
& $git -c core.pager=cat remote -v
