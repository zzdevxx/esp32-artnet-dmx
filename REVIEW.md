# Architectural & Technical Review: ESP32 Art-Net to DMX512 Converter Module
**Proyek:** Modul Hardware Wireless Art-Net Node (ZZLIGHT PROJECT)  
**Pengembang:** Andreas Restuawanta Christwara (NIM: 5312422036)  
**Program Studi:** Teknik Komputer, Universitas Negeri Semarang (UNNES)  
**Status Evaluasi:** Build terverifikasi pada core 3.3.12 dan 4.0.0; flash fisik manual dan uji PAR via QLC+ terverifikasi pada versi v5 (8 Des 2026)
**Dokumen Terkait:** [PRD.md](PRD.md) | [README.md](README.md) | [CHANGELOG.md](CHANGELOG.md) | [REPORT.pdf](docs/REPORT.pdf)

---

## 1. Ringkasan Berkas dalam Workspace & Status Integritas

| Berkas / Direktori | Tipe & Ukuran | Deskripsi & Peran Fungsional |
|:---|:---:|:---|
| **[`PRD.md`](PRD.md)** | Dokumen PRD (11.3 KB) | Dokumen spesifikasi teknis resmi, kontrak antarmuka hardware/software, dan kriteria penerimaan. |
| **[`README.md`](README.md)** | Panduan (18.5 KB) | Tutorial komprehensif 8 bab dengan indeks gambar terstruktur dan panduan pengoperasian. |
| **[`docs/REPORT.pdf`](docs/REPORT.pdf)** | Laporan PDF (19.4 MB) | Laporan penelitian akademik formal UNNES dengan 58 visual, running header-footer, dan evaluasi performa. |
| **[`CHANGELOG.md`](CHANGELOG.md)** | Log Riwayat | Catatan evolusi firmware hingga versi v5. |
| **[`images/RESULT.png`](images/RESULT.png)** | Banner 16:9 (963.4 KB) | Banner live setup (Acer Swift 3, Box X4 presisi, dan 4 PAR LED ungu, merah, oranye, hijau). |
| **[`images/`](images/)** | Katalog (22 Gambar) | 22 berkas gambar alat dan bahan berlatar belakang putih bersih murni (`#FFFFFF`). |
| **[`schematics/`](schematics/)** | Diagram (5 Berkas) | Diagram blok sistem, skematik wiring, timing DMX512-A, arsitektur FreeRTOS, dan flowchart LCD (300 DPI). |
| **[`docs/`](docs/)** | Galeri Foto (30 Foto) | Dokumentasi visual asli tahapan fabrikasi komponen, pelubangan box X4, penyolderan, dan uji coba fixture. |
| **[`firmware/artnet_dmx_v5.txt`](firmware/artnet_dmx_v5.txt)** | Source txt aktif | Source kanonis versi v5 dalam bentuk txt (repo tidak menyimpan `.ino`; isi txt disalin menjadi sketch Arduino IDE saat flash manual). |

---

## 2. Evaluasi Komparatif Firmware (riwayat sampai v5.2.0, label historis sebelum renumbering 8 Des 2026)

| Parameter Arsitektur | Firmware v1.0 (PoC) | Firmware v2.0 | Firmware v3.0 | Firmware Final (v5.2.0) | Evaluasi Teknik |
|:---|:---:|:---:|:---:|:---:|:---|
| **Model Multithreading** | Monolitik (1 Thread) | Dual-Core Unsynchronized | Dual-Core Sync | **FreeRTOS SMP Pin-to-Core** | **Grade A+**: Isolasi Core 0 menjamin perioda 43.07 Hz nominal tanpa terganggu beban jaringan (jitter belum diukur, menunggu FASE 6). |
| **Proteksi Memori DMX** | Single Buffer Global | Single Buffer Global | Double Buffer Mutex | **Lock-Free Triple Buffer + Spinlock** | **Grade A+**: Mencegah kondisi balapan (*data race*) dan robekan frame (*frame tearing*); writer tidak pernah menyentuh buffer yang sedang ditransmit. |
| **Konfigurasi Jaringan** | Hardcoded SSID | WebServer Sederhana | WebServer + Scan | **Captive Portal DNS Hijack + ArtPoll/ArtPollReply** | **Grade A+**: Otomatis membuka laman setup di Android/iOS/Windows; node terdeteksi oleh QLC+/grandMA3/Resolume via auto-discovery. |
| **Tampilan Status Display** | Teks Statis Sederhana | Update I2C Berkala | Update I2C Terstruktur | **11-State Differential LCD + Web UI 5-State** | **Grade A**: Hanya merender karakter yang berubah; web UI mematuhi kontrak 5-state & tabular numerals. |
| **Mekanisme Fail-Safe** | Tidak ada | Reconnect Loop | Auto Reconnect | **Blackout & Smart Reconnect + Live-Show Guard** | **Grade A+**: Auto blackout 10 detik, auto fallback AP jika WiFi putus >30 detik, proteksi `/scan` saat RUN mode. |

---

### 2.1 Catatan Metodologi Pengukuran

Evaluasi komparatif di atas merujuk pada **analisis desain & kode**. Angka performa kuantitatif (refresh rate 43.07 Hz nominal, jitter < 1 ms, latensi WiFi 1.8–4.2 ms, konsumsi arus 180 mA) bersifat **perhitungan/teori** atau hasil uji lunak (*software-in-the-loop*), **belum diverifikasi dengan osiloskop/logic analyzer** untuk jitter per-frame DMX fisik. Verifikasi instrumen tersebut direncanakan pada pengujian lapangan FASE 6 di Gereja GIA Deliksari.

---

## 3. Analisis Integritas Sinyal & Hardware RS-485

```text
┌─────────────────┐      UART2 (3.3V Logic)      ┌──────────────────┐     RS-485 Differential      ┌──────────────────┐
│  ESP32 MCU      │ ───────────────────────────▶ │  MAX485          │ ───────────────────────────▶ │  XLR 3-PIN       │
│  GPIO 17 (TX2)  │        DI (Data In)          │  Transceiver IC  │     Pin A (+) & Pin B (-)    │  Female Chassis  │
│  GPIO 4 (D4)    │ ───────────────────────────▶ │  DE & /RE Enable │     Terminasi 120 Ohm        │  Pin 1: Shield   │
└─────────────────┘      Active HIGH TX          └──────────────────┘     Balanced Line Driver     └──────────────────┘
```

1. **Konversi Level Logika TTL ke Diferensial RS-485:**
   * Pin TX2 (GPIO 17) ESP32 menghasilkan sinyal serial unipolar 0 - 3.3V. Modul MAX485 menerima logika ini pada pin **DI** (*Driver Input*) dan mengonversinya menjadi sepasang tegangan diferensial simetris pada Pin A dan Pin B ($V_A - V_B$).
   * Sinyal diferensial ini memberikan kekebalan sangat tinggi terhadap *Common Mode Noise* (interferensi elektromagnetik dari motor rig panggung, ballast lampu, dan kabel daya AC berdaya besar).

2. **Penguncian Driver Mode Transmit (DE & /RE):**
   * Pin **DE** (*Driver Enable*, active HIGH) dan **/RE** (*Receiver Enable*, active LOW) dihubungkan bersama ke GPIO 4 ESP32 dan dipaksa bernilai logika `HIGH` (`1`). Hal ini menempatkan MAX485 secara permanen dalam mode pemancar berkekuatan dorong penuh (*low-impedance driver*).

---

## 4. Failure Mode and Effects Analysis (FMEA) Matrix

| No | Modus Kegagalan (*Failure Mode*) | Dampak (*Impact*) | Tingkat Keparahan (*Severity*) | Mekanisme Pencegahan / Pemulihan (*Mitigation*) |
|:--:|:---|:---|:---:|:---|
| 1 | **WiFi Drop / Router Mati** | Paket Art-Net terhenti | Tinggi | Modul mencoba menyambung ulang selama 30s; jika gagal permanen, fallback ke AP Mode. |
| 2 | **Laptop Host Crash / Sleep** | Lampu tertahan di scene terakhir | Kritis | **Blackout Safety Timeout (10 Detik)** otomatis mengosongkan channel ke 0. |
| 3 | **Kabel DMX Putus / Longgar** | Fixture tidak merespons | Sedang | Penggunaan soket sasis XLR logam dengan pengunci kait (*push-latch locking mechanism*). |
| 4 | **Beban Jaringan WiFi Tinggi** | Latensi UDP meningkat | Rendah | Transmisi DMX di Core 0 tetap jalan 43.07 Hz nominal menggunakan buffer data terakhir (*zero-flicker*). |
| 5 | **Overheating Regulator 5V** | ESP32 restart mendadak | Sedang | Beban total arus hanya $\approx 180\text{ mA}$ (jauh di bawah batas adaptor 2A). |

---

## 5. Kesimpulan Review & Status Kelaikan

Dokumen ini mencatat evaluasi desain dan hasil pengujian historis yang dirujuk pada laporan proyek; sesi rilis v6 ini hanya memverifikasi kompilasi firmware, bukan operasi perangkat. Firmware belum dinyatakan lulus uji lapangan atau siap mengendalikan PAR dari hasil sesi ini. Verifikasi LCD, Wi-Fi, DMX fisik, sinyal break/MAB, dan respons fixture masih memerlukan board, transceiver, instrumen ukur, serta fixture aktual.