<#
.SYNOPSIS
    Build and, unless -BuildOnly is given, flash the ZZLIGHT ESP32 firmware.

.DESCRIPTION
    The canonical source is firmware/artnet_dmx_v6.txt (latest txt
    revision; the repo holds no .ino sketch file). Arduino's build
    requires the sketch file name to match its containing folder, so the
    script stages a copy renamed to artnet_dmx_final.ino inside an
    isolated folder named artnet_dmx_final, compiles there, validates
    the generated artifacts, and only then (without -BuildOnly) esptool
    uploads them to an explicitly named COM port. Staging/build
    directories are created under D:\ANDREAS\TEMP when present,
    otherwise under %TEMP%, and are removed again on exit.

.PARAMETER Port
    Explicit serial port, for example COM10. Required unless -BuildOnly is
    given. The flasher never guesses a port: many Bluetooth virtual COM
    ports are present on this machine and must not be selected by accident.

.PARAMETER BuildOnly
    Compile and validate artifacts only. No board needs to be connected.
    This is the preflight check to run before opening Arduino IDE.

.PARAMETER Baud
    Upload baud rate.
#>
param(
    [string]$Port = "",
    [switch]$BuildOnly,
    [ValidateRange(9600, 2000000)]
    [int]$Baud = 921600
)

$ErrorActionPreference = 'Stop'
if (-not $BuildOnly -and $Port -notmatch '^COM\d+$') {
    throw 'Port wajib diisi eksplisit, contoh: -Port COM10. Gunakan -BuildOnly untuk memeriksa build tanpa board.'
}

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RepoRoot = Split-Path -Parent $ScriptDir
$Sketch = Join-Path $RepoRoot 'firmware\artnet_dmx_v6.txt'
$Sketchbook = if ($env:ARDUINO_SKETCHBOOK) { $env:ARDUINO_SKETCHBOOK } else { Join-Path $env:USERPROFILE 'OneDrive\Documents\Arduino' }
$Cli = Join-Path $env:ProgramFiles 'Arduino IDE\resources\app\lib\backend\resources\arduino-cli.exe'
$Esp32Tools = Join-Path $env:LOCALAPPDATA 'Arduino15\packages\esp32\tools'
$WorkRoot = if (Test-Path -LiteralPath 'D:\ANDREAS\TEMP') { 'D:\ANDREAS\TEMP' } else { $env:TEMP }
$WorkDir = Join-Path $WorkRoot ('zzlight-build-' + [guid]::NewGuid().ToString('N'))
$StageDir = Join-Path $WorkDir 'artnet_dmx_final'
$StagedSketch = Join-Path $StageDir 'artnet_dmx_final.ino'
$BuildDir = Join-Path $WorkDir 'build'

if (-not (Test-Path -LiteralPath $Cli -PathType Leaf)) {
    throw "Arduino CLI tidak ditemukan: $Cli"
}
if (-not (Test-Path -LiteralPath $Sketch -PathType Leaf)) {
    throw "Sketch sumber tidak ditemukan: $Sketch"
}
if (-not (Test-Path -LiteralPath (Join-Path $Sketchbook 'libraries') -PathType Container)) {
    throw "Folder libraries sketchbook tidak ditemukan: $(Join-Path $Sketchbook 'libraries')"
}

try {
    New-Item -ItemType Directory -Force -Path $StageDir, $BuildDir | Out-Null
    Copy-Item -LiteralPath $Sketch -Destination $StagedSketch -Force

    if (-not $BuildOnly) {
        $portDevice = @(Get-PnpDevice -Class Ports -ErrorAction Stop |
            Where-Object { $_.FriendlyName -match "\($([regex]::Escape($Port))\)" -and $_.Status -eq 'OK' })
        if ($portDevice.Count -eq 0) {
            throw "Port $Port tidak ditemukan sebagai perangkat serial berstatus OK. Periksa Device Manager sebelum flash."
        }
        if ($portDevice.Count -ne 1) {
            throw "Port $Port tidak unik di daftar perangkat serial. Upload dibatalkan."
        }
        Write-Host "Pastikan ini ESP32 yang benar: $($portDevice[0].FriendlyName)"
    }

    $CompileOutput = & $Cli compile `
        --fqbn esp32:esp32:esp32doit-devkit-v1 `
        --libraries (Join-Path $Sketchbook 'libraries') `
        --build-path $BuildDir `
        $StagedSketch 2>&1
    $CompileExit = $LASTEXITCODE
    $CompileOutput | ForEach-Object { Write-Host $_ }
    if ($CompileExit -ne 0) {
        throw "Arduino compile gagal, exit code $CompileExit. Upload dibatalkan."
    }

    $BinFile = Join-Path $BuildDir 'artnet_dmx_final.ino.bin'
    $BootFile = Join-Path $BuildDir 'artnet_dmx_final.ino.bootloader.bin'
    $PartFile = Join-Path $BuildDir 'artnet_dmx_final.ino.partitions.bin'
    $BootAppFile = Join-Path $BuildDir 'boot_app0.bin'
    foreach ($file in @($BinFile, $BootFile, $PartFile, $BootAppFile)) {
        if (-not (Test-Path -LiteralPath $file -PathType Leaf)) {
            throw "Artefak hasil build tidak ditemukan: $file. Upload dibatalkan."
        }
    }

    Write-Host "Board       : DOIT ESP32 DEVKIT V1 (esp32:esp32:esp32doit-devkit-v1)"
    Write-Host "Firmware    : $BinFile"
    Write-Host "Firmware SHA-256: $((Get-FileHash -LiteralPath $BinFile -Algorithm SHA256).Hash)"

    if ($BuildOnly) {
        Write-Host 'BUILD ONLY OK: compile dan validasi artefak lulus. Tidak ada upload.'
        return
    }

    $Esptool = Get-ChildItem -LiteralPath (Join-Path $Esp32Tools 'esptool_py') -Directory -ErrorAction Stop |
        ForEach-Object { Get-ChildItem -LiteralPath $_.FullName -File -Filter 'esptool.exe' } |
        Sort-Object { [version]$_.Directory.Name } -Descending |
        Select-Object -First 1 -ExpandProperty FullName
    if (-not $Esptool) {
        throw "esptool.exe tidak ditemukan di $Esp32Tools"
    }

    Write-Host "Serial port : $Port ($($portDevice[0].FriendlyName))"
    Write-Host 'Mulai upload firmware ke perangkat yang dipilih.'

    & $Esptool `
        --chip esp32 `
        --port $Port `
        --baud $Baud `
        --before default_reset `
        --after hard_reset `
        write-flash -z `
        --flash-mode dio `
        --flash-freq 80m `
        --flash-size 4MB `
        0x1000 $BootFile `
        0x8000 $PartFile `
        0xe000 $BootAppFile `
        0x10000 $BinFile
    if ($LASTEXITCODE -ne 0) {
        throw "Upload gagal, esptool exit code $LASTEXITCODE."
    }
    Write-Host 'Upload selesai tanpa error dari esptool.'
}
finally {
    if (Test-Path -LiteralPath $WorkDir) {
        $resolvedWork = (Resolve-Path -LiteralPath $WorkDir).Path
        $resolvedRoot = (Resolve-Path -LiteralPath $WorkRoot).Path
        if ($resolvedWork.StartsWith($resolvedRoot + [IO.Path]::DirectorySeparatorChar, [StringComparison]::OrdinalIgnoreCase)) {
            Remove-Item -LiteralPath $WorkDir -Recurse -Force
        }
    }
}
