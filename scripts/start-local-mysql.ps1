# Start the private instance prepared for this workspace; leave the existing MySQL service alone.
$ErrorActionPreference = 'Stop'
$dataPath = Join-Path $env:USERPROFILE '.codex/lenshub-mysql8/data'
if (!(Test-Path -LiteralPath $dataPath)) { throw "Private MySQL data directory does not exist: $dataPath" }
if (Get-NetTCPConnection -LocalPort 3308 -State Listen -ErrorAction SilentlyContinue) {
    Write-Output 'Port 3308 is already listening. No new process started.'
    exit 0
}
$mysqlBinary = Join-Path $env:USERPROFILE '.codex/tools/mysql8/mysql-8.0.45-winx64/bin/mysqld.exe'
if (!(Test-Path -LiteralPath $mysqlBinary)) { throw 'The private MySQL 8 binary was not found; see README.md' }
$logPath = Split-Path $dataPath
$mysqlProcess = Start-Process -FilePath $mysqlBinary -ArgumentList @(
    '--no-defaults', "--datadir=`"$dataPath`"", '--port=3308', '--bind-address=127.0.0.1', '--mysqlx=0', '--console'
) -WindowStyle Hidden -RedirectStandardOutput (Join-Path $logPath 'stdout.log') -RedirectStandardError (Join-Path $logPath 'stderr.log') -PassThru
Write-Output "Started private MySQL 8 process $($mysqlProcess.Id) on port 3308."
