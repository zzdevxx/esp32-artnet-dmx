# ECOSYSTEM.md | esp32-artnet-dmx

Modul hardware Art-Net ke DMX512. ESP32 DevKit V1, MAX485, LCD 16x2 I2C. Firmware `v5.2.0`.

Dokumen ini adalah kontrak lintas repo. Setiap angka dan hash di sini diambil dari berkas aktual pada 2 Desember 2026.

---

## 1. Posisi dalam ekosistem

| Repo | Peran | Lokal | Remote |
|:---|:---|:---|:---|
| **esp32-artnet-dmx** | Firmware hardware (sumber) | `D:\ANDREAS\PERSONAL\esp32-artnet-dmx` | [github](https://github.com/zzdevxx/esp32-artnet-dmx) |
| zzluxora-thesis | Salinan firmware untuk naskah | `D:\ANDREAS\PERSONAL\zzluxora-thesis\artnet_projects` | [github](https://github.com/zzdevxx/zzluxora-thesis) |
| zzluxora | Penerima output Art-Net UDP 6454 | `D:\ANDREAS\PERSONAL\zzluxora` | [github](https://github.com/zzdevxx/zzluxora) |

Arah ketergantungan: **keluar**. Berkas di `firmware/` adalah sumber. `zzluxora-thesis/artnet_projects/` adalah salinan cermin yang wajib identik byte per byte.

Peta ekosistem lengkap: [../zzluxora/ECOSYSTEM.md](../zzluxora/ECOSYSTEM.md)

---

## 2. Berkas firmware

| Berkas | Ukuran | SHA-256 |
|:---|---:|:---|
| `artnet_dmx_final.ino` | 38.809 | `817C30A3EF651D6D19D6709F188F0A64BFB90EA025F8427E5D5385E1E4D802AB` |
| `artnet_dmx_prompt.txt` | 9.461 | `E76B96C4CE77BE903925BAE565AD7FB72CBB3EE05381233FE1C52A84CF0A4E21` |
| `artnet_dmx_v1.txt` | 2.920 | `CDE444A000B1B81C743A3B1B7BFD7CF95B76C6CA6824B34D0482787FE4CE0E32` |
| `artnet_dmx_v2.txt` | 20.029 | `53287525DA328AEC1D5DF51B6FE9BC20BBDED659E9F8A5194FD660DE1DF38CF8` |
| `artnet_dmx_v3.txt` | 23.687 | `F2D1D73D32C683616268AB7F3AD89BAADB6A53E5DCED7BA0EFE97A7CE1873EA8` |
| `artnet_dmx_v4.txt` | 23.397 | `9E6040713317D60574586A8B7A21435B02A06B623D5C09F43991309447EE31AB` |
| `artnet_dmx_v5.txt` | 38.809 | `817C30A3EF651D6D19D6709F188F0A64BFB90EA025F8427E5D5385E1E4D802AB` |

`artnet_dmx_final.ino` dan `artnet_dmx_v5.txt` identik. Itu memang disengaja: `v5` adalah label rilis, `final` adalah berkas kerja.

### Arti tiap versi

| Berkas | Isi |
|:---|:---|
| `prompt` | Permintaan awal: daftar bahan, wiring, dan target tampilan LCD |
| `v1` | PoC pertama, WiFiManager, pustaka ArtnetWifi |
| `v2` | WebServer setup dan monitor, WPA2-Enterprise, auto-reconnect |
| `v3` | Double buffering dengan spinlock |
| `v4` | Captive portal, jam sisi klien, tipografi |
| `v5` | Hardened Production Master `v5.2.0` |
| `final` | Salinan berkas kerja dari `v5` |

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

## 4. Kemampuan firmware v5.2.0

Dari header `artnet_dmx_final.ino`:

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

1. Berkas apa pun di `firmware/` yang diubah wajib disalin ke `zzluxora-thesis/artnet_projects/` dengan nama yang sama.
2. Jangan mengubah isi salinan secara terpisah. Perbaiki sumber, lalu salin.
3. `verify_ecosystem.py` di `zzluxora/tools/` memeriksa paritas ini. Jalankan setelah perubahan.
4. Cara memeriksa paritas tanpa Python:

```powershell
$fw='D:\ANDREAS\PERSONAL\esp32-artnet-dmx\firmware'
$th='D:\ANDREAS\PERSONAL\zzluxora-thesis\artnet_projects'
Get-ChildItem $fw -File | ForEach-Object {
  $b = Join-Path $th $_.Name
  $same = (Test-Path $b) -and ((Get-FileHash $_.FullName).Hash -eq (Get-FileHash $b).Hash)
  "{0} -> {1}" -f $_.Name, $(if ($same) {'MATCH'} else {'DRIFT'})
}
```

5. Perubahan firmware yang mengubah versi wajib memperbarui `REVIEW.md`, `CHANGELOG.md`, dan angka versi di naskah skripsi.

---

## 6. Status verifikasi terakhir

| Pemeriksaan | Hasil |
|:---|:---|
| Tujuh berkas firmware vs `zzluxora-thesis/artnet_projects` | semua MATCH |
| Versi firmware | `v5.2.0` |
| Branch | `main`, upstream `github/main` |
| Remote | `origin`, `codeberg`, `github` |
| Commit terakhir | `f67041f` 30 Nov 2026 |

---

## 7. Bagian lain ekosistem

| Ekosistem | Repo | Dokumen |
|:---|:---|:---|
| Banklycs | banklycs, banklycs-download | [../banklycs/ECOSYSTEM.md](../banklycs/ECOSYSTEM.md) |
| Kinglight | kinglight, kinglight-download | [../kinglight/ECOSYSTEM.md](../kinglight/ECOSYSTEM.md) |
| ZZLUXORA (skripsi) | esp32-artnet-dmx, zz-fixture, zzluxora, zzluxora-download, zzluxora-thesis | [../zzluxora/ECOSYSTEM.md](../zzluxora/ECOSYSTEM.md) |
