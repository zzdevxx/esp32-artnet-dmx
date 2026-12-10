$ErrorActionPreference = 'Stop'
$TestDir = Split-Path -Parent $MyInvocation.MyCommand.Path

& python (Join-Path $TestDir 'test_logic.py')
if ($LASTEXITCODE -ne 0) { throw "Logic tests failed with exit code $LASTEXITCODE." }

& (Join-Path $TestDir 'run_host_tests.ps1')
if ($LASTEXITCODE -ne 0) { throw "Host boundary tests failed with exit code $LASTEXITCODE." }

Write-Host 'PASS: logic tests and host boundary tests succeeded.'
