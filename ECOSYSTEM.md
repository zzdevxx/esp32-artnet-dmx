# ECOSYSTEM.md | esp32-artnet-dmx

Modul hardware Art-Net ke DMX512. ESP32 DevKit V1, MAX485, LCD 16x2 I2C. Source firmware aktif berbentuk txt, yaitu `firmware/artnet_dmx_v5.txt` (versi v5). Repo ini tidak menyimpan sketch `.ino`; untuk Arduino IDE, isi txt disalin menjadi sketch lewat `tools/sync_to_arduino_ide.ps1` atau copy-paste manual dari editor teks.

Dokumen ini adalah kontrak lintas repo. Ukuran dan hash diperbarui setelah setiap rilis dari berkas aktual.

---

## 1. Posisi dalam ekosistem

| Repo | Peran | Lokal | Remote |
|:---|:---|:---|:---|
| **esp32-artnet-dmx** | Firmware hardware (sumber) | `D:\ANDREAS\PERSONAL\esp32-artnet-dmx` | [github](https://github.com/zzdevxx/esp32-artnet-dmx) |
| zzluxora-thesis | Salinan firmware untuk naskah | `D:\ANDREAS\PERSONAL\zzluxora-thesis\artnet_projects` | [github](https://github.com/zzdevxx/zzluxora-thesis) |
| zzluxora | Penerima output Art-Net UDP 6454 | `D:\ANDREAS\PERSONAL\zzluxora` | [github](https://github.com/zzdevxx/zzluxora) |

Arah ketergantungan: **satu arah** dari `esp32-artnet-dmx/firmware/` ke `zzluxora-thesis/artnet_projects/`. Source aktif adalah txt revisi terbaru (`artnet_dmx_v5.txt` saat ini); txt versi lebih lama adalah arsip snapshot dan tidak diubah. Hanya file `artnet_dmx_*` yang dipasangkan ke cermin; tes/helper lokal tidak disalin.

Peta ekosistem lengkap: [../zzluxora/ECOSYSTEM.md](../zzluxora/ECOSYSTEM.md)

---

## 2. Berkas firmware dan snapshot

Txt revisi terbaru adalah satu-satunya source kerja. Untuk build, isi txt disalin menjadi sketch `.ino` di folder staging atau sketchbook (Arduino IDE tidak mengedit source txt langsung). Berkas v5 di folder ini adalah **versi v5** dan menjadi source aktif. Revisi berikutnya dibuat sebagai `artnet_dmx_v6.txt` baru; txt lama tidak ditulis ulang.

Setiap file dengan prefix `artnet_dmx_` dipasangkan ke `zzluxora-thesis/artnet_projects/` dengan nama sama. File helper/test lokal tanpa prefix `artnet_dmx_` hanya berada di repo sumber.

| File rilis aktif | Ukuran byte | SHA-256 |
|:---|---:|:---|
| `artnet_dmx_v5.txt` | 41.303 | `4F04F4C0BDF738EF052C2692915F685E176FB6D8BE0CCFF0292B51A17DF98AD3` |

SHA-256 lima pasangan txt firmware sudah dicocokkan setelah salin. Prompt perancangan awal dipindah ke `zzluxora-thesis/notes/artnet_prompt.txt` pada 7 Desember 2026. Pada renumbering 8 Desember 2026, v5 lama yang buggy dihapus dan v6 lama direname menjadi v5 ini.

### Arti tiap versi

| Berkas | Isi |
|:---|:---|
| `prompt` | (Dipindah 7 Des 2026 ke `zzluxora-thesis/notes/artnet_prompt.txt`) Permintaan awal: daftar bahan, wiring, dan target tampilan LCD |
| `v1` | PoC pertama, WiFiManager, pustaka ArtnetWifi |
| `v2` | WebServer setup dan monitor, WPA2-Enterprise, auto-reconnect |
| `v3` | Double buffering dengan spinlock |
| `v4` | Captive portal, jam sisi klien, tipografi |
| `v5` | Source aktif: hardening produksi dan koreksi validasi paket (txt-only sejak 7 Des 2026; berkas `.ino` final dihapus dari repo; dinomori ulang dari v6 pada 8 Des 2026 setelah v5 lama yang buggy dihapus) |

---

## 3. Kontrak perangkat keras

| Komponen | Pin |
|:---|:---|
| MAX485 VCC | ESP32 VIN |
| MAX485 GND | ESP32 GND |
| MAX485 DE/RE | ESP32 D4 |
| MAX485 DI | ESP32 TX2 (D17) |
| MAX485 RO | ESP32 RX2 (D16), tidak dipakai |
| XLR pin 1 | GND |
| XLR pin 2 | B |
| XLR pin 3 | A |
| LCD VCC | ESP32 VIN |
| LCD GND | ESP32 GND |
| LCD SDA | ESP32 D21 |
| LCD SCL | ESP32 D22 |

---

## 4. Firmware v5 (source aktif txt)

Dari source txt aktif `artnet_dmx_v5.txt`:

1. Kepatuhan Art-Net 4, Port-Address 15-bit, ProtVer minimal 14.
2. ArtPoll dan ArtPollReply untuk penemuan node oleh QLC+, grandMA, Resolume.
3. Triple buffering tanpa lock dengan pertukaran pointer atomik.
4. Pengurasan antrean soket UDP.
5. Modem sleep Wi-Fi dimatikan.
6. Timeout I2C untuk melindungi bus dari getaran.
7. Pemindaian Wi-Fi diblokir saat mode RUN.
8. Auto-reconnect latar belakang permanen.
9. Mesin status display tanpa blocking.
10. Pengerasan keamanan web: `textContent`, validasi form, escape JSON.
11. Registrasi rute web sekali jalan.
12. Feeder watchdog FreeRTOS.
13. UI dengan angka tabular dan kontrak tombol lima status.

---

## 5. Aturan sinkronisasi

1. Hanya file `artnet_dmx_*` yang dipasangkan ke `zzluxora-thesis/artnet_projects/`; helper dan tes bernama lain tinggal di repo sumber.
2. Jangan mengubah mirror secara terpisah. Perbarui sumber, lalu salin pasangan satu arah.
3. `zzluxora/tools/verify_ecosystem.py` memeriksa pasangan secara dinamis, termasuk file baru dan file ekstra. Jalankan setelah sinkronisasi.
4. Cara memeriksa pasangan berkas:

```powershell
$fw='D:\ANDREAS\PERSONAL\esp32-artnet-dmx\firmware'
$th='D:\ANDREAS\PERSONAL\zzluxora-thesis\artnet_projects'
Get-ChildItem $fw -File -Filter 'artnet_dmx_*' | ForEach-Object {
  $b = Join-Path $th $_.Name
  $same = (Test-Path $b) -and ((Get-FileHash $_.FullName -Algorithm SHA256).Hash -eq (Get-FileHash $b -Algorithm SHA256).Hash)
  "{0} -> {1}" -f $_.Name, $(if ($same) {'MATCH'} else {'DRIFT'})
}
```

5. Perubahan versi wajib memperbarui `REVIEW.md`, `CHANGELOG.md`, file `artnet_dmx_vN.txt`, dan versi firmware yang dicatat skripsi berdasarkan bukti terverifikasi.

---

## 6. Status verifikasi rilis korektif

| Pemeriksaan | Hasil |
|:---|:---|
| Versi firmware | `v5` |
| Source aktif txt | `artnet_dmx_v5.txt` (prompt awal di `zzluxora-thesis/notes/artnet_prompt.txt`) |
| Arduino CLI compile | lulus pada ESP32 core 3.3.12 dan 4.0.0 dengan library `LiquidCrystal_I2C` 2.0.0 (`architectures=all`) terpasang di sketchbook; sketchbook sketch dibuka bersih di Arduino IDE 2.3.11 dan board DOIT ESP32 DEVKIT V1 terpilih |
| Uji firmware fisik / PAR | terverifikasi 8 Des 2026: flash manual (sketch kosong pembersih lalu source ini) sukses, LCD boot normal, QLC+ Universe 0 menyalakan PAR |
| Pasangan firmware `artnet_dmx_*` | 5/5 hash MATCH dengan mirror |
| Branch | `main`, upstream `github/main` |
| Remote | `origin`, `codeberg`, `github` |

---

## 7. Bagian lain ekosistem

| Ekosistem | Repo | Dokumen |
|:---|:---|:---|
| Banklycs | banklycs, banklycs-download | [../banklycs/ECOSYSTEM.md](../banklycs/ECOSYSTEM.md) |
| Kinglight | kinglight, kinglight-download | [../kinglight/ECOSYSTEM.md](../kinglight/ECOSYSTEM.md) |
| ZZLUXORA (skripsi) | esp32-artnet-dmx, zz-fixture, zzluxora, zzluxora-download, zzluxora-thesis | [../zzluxora/ECOSYSTEM.md](../zzluxora/ECOSYSTEM.md) |
