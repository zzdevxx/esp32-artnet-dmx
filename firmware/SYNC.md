# SYNC.md | firmware/

Folder ini adalah **sumber** firmware modul Art-Net ke DMX512. Cermin satu arah ada di repo skripsi: `zzluxora-thesis/artnet_projects/`. Banner di kepala setiap txt merujuk `CHANGELOG.md` pada folder yang sama, jadi berkas itu ikut dicerminkan.

Folder ini tidak menyimpan sketch `.ino`. Source aktif adalah txt revisi terbaru (`artnet_dmx_v6.txt` saat ini). Txt versi lama adalah arsip snapshot rilis dan tidak ditulis ulang; revisi berikutnya dibuat sebagai berkas txt baru (`artnet_dmx_v7.txt` dst) dan menjadi source aktif sejak itu.

Flash manual di Arduino IDE dilakukan dengan copy-paste: buka txt aktif di editor teks (misalnya Notepad++), salin semua, lalu tempel semua ke sketch baru di Arduino IDE. Arduino IDE sendiri mensyaratkan sketch `.ino` di folder bernama sama dengan sketch, jadi IDE tidak membuka source txt dari folder ini secara langsung. Jalur script setara: jalankan `../tools/sync_to_arduino_ide.ps1` dari repo `esp32-artnet-dmx`; skrip menyalin txt aktif ke `<sketchbook>\artnet_dmx_final\artnet_dmx_final.ino`, menolak menimpa salinan yang berbeda dari repo kecuali dengan `-Force`, lalu sketchbook sketch dibuka di IDE. `tools/flash.ps1` memakai staging yang sama di direktori TEMP dari source txt aktif dan mendukung `-BuildOnly` untuk pemeriksaan build tanpa board.

Berkas yang dipasangkan ke mirror adalah `artnet_dmx_*` dan `CHANGELOG.md`. Tes dan helper lokal tanpa prefix tersebut (`tests/`) tetap di repo sumber. Jangan mengedit mirror secara terpisah.

---

## 1. Pasangan folder

| Peran | Path |
|:---|:---|
| Sumber | `D:\ANDREAS\PERSONAL\esp32-artnet-dmx\firmware` |
| Cermin | `D:\ANDREAS\PERSONAL\zzluxora-thesis\artnet_projects` |

Arah: satu arah, sumber ke cermin.

---

## 2. Berkas firmware berpasangan

Semua file dengan prefix `artnet_dmx_` wajib berpasangan antara sumber dan mirror, ditambah `CHANGELOG.md`. Helper/test lokal tanpa prefix tersebut tidak disalin.

| Berkas | Ukuran byte | SHA-256 |
|:---|---:|:---|
| `artnet_dmx_v1.txt` | 3.089 | `D9E7DA8589D7C976C08A8A9DFC920CD68573BDF256DB875674EAE634A845AFB6` |
| `artnet_dmx_v2.txt` | 20.192 | `974D3C4CBE4F2B778B8F2D639BF919A6D7037B2BA4596A273E6DCB9C057334F7` |
| `artnet_dmx_v3.txt` | 23.850 | `E0730FCADE0063DD025DA1C67D52639516C825A04CA041222F064F7765F2A2C2` |
| `artnet_dmx_v4.txt` | 23.560 | `D733E8C1F48B1FE28F799B8425047AE3897AD2D4BBD90FBECF3790EEC2933D50` |
| `artnet_dmx_v5.txt` | 38.941 | `1D33F7F226E08DF58DE3578032BD4EEA1FAB5839A344A7FFCC3314F4AEB0AA44` |
| `artnet_dmx_v6.txt` | 39.380 | `E7FF315852E09F15E375FB30A3D852FAD1ADD5F0E394DA3EEE40111CC90EE645` |
| `CHANGELOG.md` | 27.127 | `BA522D8717D031CFDA229DAAEA08C31A770EF7CA0A4041ED192DA86E053BDE06` |

Pemeriksaan SHA-256 pasca-salin: semua 6 pasangan txt MATCH. `artnet_dmx_v6.txt` adalah source aktif; versi source adalah v6. Prompt perancangan awal tidak lagi di folder ini; lokasinya sekarang `zzluxora-thesis/notes/artnet_prompt.txt`. Ukuran dan hash di atas adalah keadaan sesudah banner revisi 7 Desember 2026 (banner hanya komentar, +6 baris per berkas).

---

## 3. Salin ke mirror

```powershell
$fw='D:\ANDREAS\PERSONAL\esp32-artnet-dmx\firmware'
$th='D:\ANDREAS\PERSONAL\zzluxora-thesis\artnet_projects'
Get-ChildItem $fw -File | Where-Object { $_.Name -like 'artnet_dmx_*' -or $_.Name -eq 'CHANGELOG.md' } | Copy-Item -Destination $th -Force
```

Salin hanya berkas `artnet_dmx_*` dan `CHANGELOG.md` (7 berkas). Jangan salin `tests/` atau helper lokal tanpa prefix tersebut. Jangan mengedit mirror secara langsung.

---

## 4. Periksa paritas sebelum commit

```powershell
$fw='D:\ANDREAS\PERSONAL\esp32-artnet-dmx\firmware'
$th='D:\ANDREAS\PERSONAL\zzluxora-thesis\artnet_projects'
Get-ChildItem $fw -File | Where-Object { $_.Name -like 'artnet_dmx_*' -or $_.Name -eq 'CHANGELOG.md' } | ForEach-Object {
  $b = Join-Path $th $_.Name
  $same = (Test-Path $b) -and ((Get-FileHash $_.FullName).Hash -eq (Get-FileHash $b).Hash)
  "{0} -> {1}" -f $_.Name, $(if ($same) {'MATCH'} else {'DRIFT'})
}
```

Semua baris harus `MATCH` sebelum commit. Bila ada `DRIFT`, salin berkasnya, jangan mengedit cermin.

---

## 5. Kapan wajib menyentuh repo ketiga

| Perubahan | Dampak lanjutan |
|:---|:---|
| Versi firmware naik | Perbarui `REVIEW.md`, `CHANGELOG.md`, dan angka versi di naskah skripsi |
| Perubahan protokol Art-Net | Periksa `zzluxora/core/artnet_sender.py` (port 6454, panjang paket 530 byte) |
| Perubahan pin perangkat keras | Perbarui tabel perangkat keras di `../ECOSYSTEM.md` dan panduan LCD di naskah |
| Berkas baru ditambahkan | Tambahkan ke daftar bagian 2 dan ke `zzluxora/tools/verify_ecosystem.py` |

`verify_ecosystem.py` memuat daftar berkas secara eksplisit. Berkas baru tidak akan diperiksa sampai daftarnya diperbarui.

---

## 6. Dokumen terkait

| Dokumen | Lokasi |
|:---|:---|
| Kontrak lintas repo ekosistem | [../ECOSYSTEM.md](../ECOSYSTEM.md) |
| Ikhtisar skripsi | [../../zzluxora-thesis/ECOSYSTEM.md](../../zzluxora-thesis/ECOSYSTEM.md) |
| Sisi cermin | [../../zzluxora-thesis/artnet_projects/SYNC.md](../../zzluxora-thesis/artnet_projects/SYNC.md) |
