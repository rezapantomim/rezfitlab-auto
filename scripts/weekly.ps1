# Weekly writer: runs Claude Code headless with the rezfitlab-weekly skill, then sends the report to Telegram.
# Started by Windows Task Scheduler (see scripts/install-schedule.ps1). Log: work/weekly-<date>.log
$ErrorActionPreference = 'Continue'
# UTF-8 everywhere, or Turkish letters (ı ş ğ ç ö ü İ) arrive in Telegram as "??"
[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding $false
$OutputEncoding = New-Object System.Text.UTF8Encoding $false
$env:PYTHONIOENCODING = 'utf-8'
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
New-Item -ItemType Directory -Force -Path "$root\work" | Out-Null
$log = "$root\work\weekly-$(Get-Date -Format yyyyMMdd).log"

$prompt = 'Run the rezfitlab-weekly skill now: plan, write, check and queue next week''s episodes, push them, and end with the short report.'
$report = claude -p $prompt --permission-mode acceptEdits 2>&1 | Tee-Object -FilePath $log | Out-String

# last 3500 characters of the report -> Telegram (needs TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID in .env)
$envFile = "$root\.env"
if (Test-Path $envFile) {
  Get-Content $envFile | Where-Object { $_ -match '^\s*(TELEGRAM_[A-Z_]+)\s*=\s*(.+)$' } | ForEach-Object {
    $k, $v = $_ -split '=', 2; [Environment]::SetEnvironmentVariable($k.Trim(), $v.Trim().Trim('"'))
  }
}
$tail = if ($report.Length -gt 3500) { $report.Substring($report.Length - 3500) } else { $report }
$tail | python -m pipeline.notify

# the week's Shorts -> Instagram automation folders on D: (until folder 30 is filled), result -> Telegram
$insta = python tools\instagram_export.py 2>&1 | Tee-Object -FilePath "$root\work\instagram-$(Get-Date -Format yyyyMMdd).log" | Out-String
$insta | python -m pipeline.notify
