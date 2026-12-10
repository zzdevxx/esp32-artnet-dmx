# SYNC.md | firmware/

Folder ini adalah **sumber** firmware modul Art-Net ke DMX512. Cermin satu arah ada di repo skripsi: `zzluxora-thesis/artnet_projects/`. Banner di kepala setiap txt merujuk `CHANGELOG.md` pada folder yang sama, jadi berkas itu ikut dicerminkan.

Folder ini tidak menyimpan sketch `.ino`. Source aktif adalah txt revisi terbaru (`artnet_dmx_v5.txt` saat ini). Txt versi lama adalah arsip snapshot rilis dan tidak ditulis ulang; revisi berikutnya dibuat sebagai berkas txt baru (`artnet_dmx_v6.txt` dst) dan menjadi source aktif sejak itu.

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
| `artnet_dmx_v1.txt` | 3.089 | `7CE7B838622E7BBD8359166C0BCF46E1C4360C9EF7BCBCD4AD86C9CD2B36E310` |
| `artnet_dmx_v2.txt` | 20.192 | `67503A0782E1D1AFCFADCDF5265FAC094F3CD8F1A39DE44E392D1EE0DDEB3C0A` |
| `artnet_dmx_v3.txt` | 23.850 | `D4AEEB8BFF5D59913ED4C981987EDD8F405EC3C0E9C6A7506399B99698CC6F21` |
| `artnet_dmx_v4.txt` | 23.560 | `283128639452DECE7FEDF94D5A694AFD2B7DAF02C4211E663C6B4CC5F3493612` |
| `artnet_dmx_v5.txt` | 41.303 | `4F04F4C0BDF738EF052C2692915F685E176FB6D8BE0CCFF0292B51A17DF98AD3` |
| `CHANGELOG.md` | 32.136 | `551D77BE81843198DC861A28D5B2D21964BDCCEF57992B44EDC54F1E0E5594CB` |

Pemeriksaan SHA-256 pasca-salin: semua 5 pasangan txt MATCH. `artnet_dmx_v5.txt` adalah source aktif; versi source adalah v5. Prompt perancangan awal tidak lagi di folder ini; lokasinya sekarang `zzluxora-thesis/notes/artnet_prompt.txt`. Ukuran dan hash di atas adalah keadaan sesudah banner revisi dan renumbering 8 Desember 2026 (v5 lama yang buggy dihapus; v6 lama direname menjadi v5).

---

## 3. Salin ke mirror

```powershell
$fw='D:\ANDREAS\PERSONAL\esp32-artnet-dmx\firmware'
$th='D:\ANDREAS\PERSONAL\zzluxora-thesis\artnet_projects'
Get-ChildItem $fw -File | Where-Object { $_.Name -like 'artnet_dmx_*' -or $_.Name -eq 'CHANGELOG.md' } | Copy-Item -Destination $th -Force
```

Salin hanya berkas `artnet_dmx_*` dan `CHANGELOG.md` (6 berkas). Jangan salin `tests/` atau helper lokal tanpa prefix tersebut. Jangan mengedit mirror secara langsung. Bila sebuah berkas txt dihapus di sumber, hapus juga pasangan lamanya di mirror agar cermin tidak menyisakan berkas basi.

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
