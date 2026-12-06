# SYNC.md | firmware/

Folder ini adalah **sumber** firmware modul Art-Net ke DMX512. Cermin satu arah ada di repo skripsi: `zzluxora-thesis/artnet_projects/`.

Folder ini tidak menyimpan sketch `.ino`. Source aktif adalah txt revisi terbaru (`artnet_dmx_v6.txt` saat ini). Txt versi lama adalah arsip snapshot rilis dan tidak ditulis ulang; revisi berikutnya dibuat sebagai berkas txt baru (`artnet_dmx_v7.txt` dst) dan menjadi source aktif sejak itu.

Flash manual di Arduino IDE dilakukan dengan copy-paste: buka txt aktif di editor teks (misalnya Notepad++), salin semua, lalu tempel semua ke sketch baru di Arduino IDE. Arduino IDE sendiri mensyaratkan sketch `.ino` di folder bernama sama dengan sketch, jadi IDE tidak membuka source txt dari folder ini secara langsung. Jalur script setara: jalankan `../tools/sync_to_arduino_ide.ps1` dari repo `esp32-artnet-dmx`; skrip menyalin txt aktif ke `<sketchbook>\artnet_dmx_final\artnet_dmx_final.ino`, menolak menimpa salinan yang berbeda dari repo kecuali dengan `-Force`, lalu sketchbook sketch dibuka di IDE. `tools/flash.ps1` memakai staging yang sama di direktori TEMP dari source txt aktif dan mendukung `-BuildOnly` untuk pemeriksaan build tanpa board.

Hanya berkas `artnet_dmx_*` yang dipasangkan dan disalin dari folder ini ke mirror dengan nama yang sama. Tes dan helper lokal tanpa prefix tersebut tetap di repo sumber. Jangan mengedit mirror secara terpisah.

---

## 1. Pasangan folder

| Peran | Path |
|:---|:---|
| Sumber | `D:\ANDREAS\PERSONAL\esp32-artnet-dmx\firmware` |
| Cermin | `D:\ANDREAS\PERSONAL\zzluxora-thesis\artnet_projects` |

Arah: satu arah, sumber ke cermin.

---

## 2. Berkas firmware berpasangan

Semua file dengan prefix `artnet_dmx_` wajib berpasangan antara sumber dan mirror. Helper/test lokal tanpa prefix tersebut tidak disalin.

| Berkas | Ukuran byte | SHA-256 |
|:---|---:|:---|
| `artnet_dmx_prompt.txt` | 9.461 | `E76B96C4CE77BE903925BAE565AD7FB72CBB3EE05381233FE1C52A84CF0A4E21` |
| `artnet_dmx_v1.txt` | 2.920 | `CDE444A000B1B81C743A3B1B7BFD7CF95B76C6CA6824B34D0482787FE4CE0E32` |
| `artnet_dmx_v2.txt` | 20.029 | `53287525DA328AEC1D5DF51B6FE9BC20BBDED659E9F8A5194FD660DE1DF38CF8` |
| `artnet_dmx_v3.txt` | 23.687 | `F2D1D73D32C683616268AB7F3AD89BAADB6A53E5DCED7BA0EFE97A7CE1873EA8` |
| `artnet_dmx_v4.txt` | 23.397 | `9E6040713317D60574586A8B7A21435B02A06B623D5C09F43991309447EE31AB` |
| `artnet_dmx_v5.txt` | 38.809 | `817C30A3EF651D6D19D6709F188F0A64BFB90EA025F8427E5D5385E1E4D802AB` |
| `artnet_dmx_v6.txt` | 39.251 | `6F89F7E701206744FAB622E77622C12F1B462F0BF39402C0D98D5A89959D0471` |

Pemeriksaan SHA-256 pasca-salin: semua 7 pasangan txt MATCH. `artnet_dmx_v6.txt` adalah source aktif; label v6 adalah nomor revisi txt, versi software di dalam source adalah v5.2.1.

---

## 3. Salin ke mirror

```powershell
$fw='D:\ANDREAS\PERSONAL\esp32-artnet-dmx\firmware'
$th='D:\ANDREAS\PERSONAL\zzluxora-thesis\artnet_projects'
Get-ChildItem $fw -File -Filter 'artnet_dmx_*' | Copy-Item -Destination $th -Force
```

Salin hanya berkas dengan prefix `artnet_dmx_`. Jangan salin `tests/` atau helper lokal tanpa prefix tersebut. Jangan mengedit mirror secara langsung.

---

## 4. Periksa paritas sebelum commit

```powershell
$fw='D:\ANDREAS\PERSONAL\esp32-artnet-dmx\firmware'
$th='D:\ANDREAS\PERSONAL\zzluxora-thesis\artnet_projects'
Get-ChildItem $fw -File -Filter 'artnet_dmx_*' | ForEach-Object {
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
