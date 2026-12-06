$ErrorActionPreference = 'Stop'
$TestDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$FirmwareDir = Split-Path -Parent $TestDir
$Source = Join-Path $FirmwareDir 'artnet_dmx_v6.txt'
$Test = Join-Path $TestDir 'test_artnet_dmx_length.cpp'
$TempRoot = Join-Path 'D:\ANDREAS\TEMP' 'esp32-artnet-dmx-host-test'
New-Item -ItemType Directory -Force -Path $TempRoot | Out-Null

$sourceText = [System.IO.File]::ReadAllText($Source)
$production = [regex]::Match($sourceText, 'static bool validateArtDmxLength\(uint16_t length, size_t availablePayload\) \{\r?\n[^}]+\}')
if (-not $production.Success) { throw 'Production parser helper was not found in artnet_dmx_v6.txt.' }
$testText = [System.IO.File]::ReadAllText($Test)
$testFunction = [regex]::Match($testText, 'static bool validateArtDmxLength\(uint16_t length, size_t availablePayload\) \{\r?\n[^}]+\}')
if (-not $testFunction.Success) { throw 'The test file has no production-helper insertion slot.' }
foreach ($case in @('validateArtDmxLength(2, 2)', 'validateArtDmxLength(512, 512)', 'validateArtDmxLength(3, 3)', 'validateArtDmxLength(4, 3)')) {
    if (-not $testText.Contains($case)) { throw "Required boundary assertion missing: $case" }
}
$testText = $testText.Replace($testFunction.Value, $production.Value)
$Generated = Join-Path $TempRoot 'test_artnet_dmx_length.cpp'
[System.IO.File]::WriteAllText($Generated, $testText, [System.Text.UTF8Encoding]::new($false))

$Vs = 'C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools'
$Vc = Join-Path $Vs 'VC\Tools\MSVC\14.44.35207'
$Sdk = 'C:\Program Files (x86)\Windows Kits\10'
$env:INCLUDE = (Join-Path $Vc 'include') + ';' + (Join-Path $Sdk 'Include\10.0.26100.0\ucrt') + ';' + (Join-Path $Sdk 'Include\10.0.26100.0\shared') + ';' + (Join-Path $Sdk 'Include\10.0.26100.0\um')
$env:LIB = (Join-Path $Vc 'lib\x64') + ';' + (Join-Path $Sdk 'Lib\10.0.26100.0\ucrt\x64') + ';' + (Join-Path $Sdk 'Lib\10.0.26100.0\um\x64')
$Compiler = Join-Path $Vc 'bin\Hostx64\x64\cl.exe'
$Executable = Join-Path $TempRoot 'test_artnet_dmx_length.exe'
& $Compiler /nologo /std:c++17 /EHsc /W4 /WX /Fe:$Executable $Generated
if ($LASTEXITCODE -ne 0) { throw "MSVC compile failed with exit code $LASTEXITCODE." }
& $Executable
if ($LASTEXITCODE -ne 0) { throw "Host assertions failed with exit code $LASTEXITCODE." }
Write-Host 'PASS: boundary assertions ran against the helper extracted from the production sketch.'
