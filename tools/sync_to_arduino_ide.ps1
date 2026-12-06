<#
.SYNOPSIS
    Copy the canonical firmware sketch into the Arduino IDE sketchbook.

.DESCRIPTION
    The canonical source is firmware/artnet_dmx_v6.txt (latest txt
    revision; the repo holds no .ino sketch file). Arduino IDE requires
    a sketch file to live in a folder with the same name and with the
    .ino extension, so this script copies the txt source to
    <sketchbook>\artnet_dmx_final\artnet_dmx_final.ino so the sketch can
    be opened and uploaded from Arduino IDE manually. The copy-paste
    method (open the txt in Notepad++, paste all into a new IDE sketch)
    works too and needs no script.

    The repo file stays canonical. Run this script again before every IDE
    upload. If the sketchbook copy was edited in the IDE and now differs
    from the repo file, the script refuses to overwrite it unless -Force
    is given, so IDE-side edits are never lost silently.

.PARAMETER Force
    Overwrite a differing sketchbook copy.

.PARAMETER OpenIde
    Launch Arduino IDE with the sketchbook sketch after copying.
#>
param(
    [switch]$Force,
    [switch]$OpenIde
)

$ErrorActionPreference = 'Stop'
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RepoRoot = Split-Path -Parent $ScriptDir
$Source = Join-Path $RepoRoot 'firmware\artnet_dmx_v6.txt'
$Sketchbook = if ($env:ARDUINO_SKETCHBOOK) { $env:ARDUINO_SKETCHBOOK } else { Join-Path $env:USERPROFILE 'OneDrive\Documents\Arduino' }
$SketchDir = Join-Path $Sketchbook 'artnet_dmx_final'
$Destination = Join-Path $SketchDir 'artnet_dmx_final.ino'

if (-not (Test-Path -LiteralPath $Source -PathType Leaf)) {
    throw "Sketch sumber tidak ditemukan: $Source"
}

$sourceHash = (Get-FileHash -LiteralPath $Source -Algorithm SHA256).Hash
if (Test-Path -LiteralPath $Destination -PathType Leaf) {
    $destHash = (Get-FileHash -LiteralPath $Destination -Algorithm SHA256).Hash
    if ($destHash -ne $sourceHash -and -not $Force) {
        throw "Salinan sketchbook berbeda dari repo (repo $sourceHash, sketchbook $destHash). `nSalin perubahan IDE kembali ke repo, atau jalankan ulang dengan -Force untuk menimpanya dengan versi repo."
    }
}

New-Item -ItemType Directory -Force -Path $SketchDir | Out-Null
Copy-Item -LiteralPath $Source -Destination $Destination -Force

$destHashAfter = (Get-FileHash -LiteralPath $Destination -Algorithm SHA256).Hash
if ($destHashAfter -ne $sourceHash) {
    throw "Hash salinan tidak cocok setelah salin. Upload dibatalkan."
}

Write-Host "Sumber       : $Source"
Write-Host "Sketchbook   : $Destination"
Write-Host "SHA-256      : $sourceHash"
Write-Host 'Buka sketch tersebut di Arduino IDE (File > Sketchbook > artnet_dmx_final), pilih board DOIT ESP32 DEVKIT V1 dan port COM yang benar, lalu Upload.'

if ($OpenIde) {
    $IdeExe = Join-Path $env:ProgramFiles 'Arduino IDE\Arduino IDE.exe'
    if (-not (Test-Path -LiteralPath $IdeExe -PathType Leaf)) {
        throw "Arduino IDE tidak ditemukan: $IdeExe"
    }
    Start-Process -FilePath $IdeExe -ArgumentList "`"$Destination`""
    Write-Host 'Arduino IDE dibuka dengan sketchbook sketch.'
}
