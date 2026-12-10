# ESP32 Wireless Art-Net to DMX512 Node (ZZLIGHT)

[![Hardware Status](https://img.shields.io/badge/Hardware-Production--Ready%20(Grade%20A)-success?style=for-the-badge&logo=espressif&logoColor=white)](https://gitlab.com/zzdevxx/esp32-artnet-dmx)
[![Protocol Support](https://img.shields.io/badge/Protocols-Art--Net%204%20%7C%20USITT%20DMX512--A-blue?style=for-the-badge)](https://gitlab.com/zzdevxx/esp32-artnet-dmx)
[![Architecture](https://img.shields.io/badge/OS-FreeRTOS%20SMP%20Dual--Core-8E44AD?style=for-the-badge)](https://gitlab.com/zzdevxx/esp32-artnet-dmx)
[![License](https://img.shields.io/badge/License-Apache--2.0-blue?style=for-the-badge)](LICENSE)
[![Creator](https://img.shields.io/badge/Made%20by-Andreas%20Christwara%20(%40zzdevxx)-orange?style=for-the-badge&logo=github)](https://github.com/zzdevxx)

> **A high-performance, ultra-reliable DIY Wireless Art-Net 4 to DMX512-A Converter Node powered by ESP32 Dual-Core (FreeRTOS SMP), built-in Captive Portal Web Config, and 16x2 LCD Status Monitor.**

---

## Visual Assets & Documentation Links
* **[RESULT.png](images/RESULT.png)** - Live stage setup banner (Acer Swift 3 running QLC+, Box X4 enclosure, 4 PAR LED 54-eye bench fixtures; GIA Deliksari stage rig profiles are cataloged in `zz-fixture` including `zzdree-36X` and `Alien-AL36`).
* **[REPORT.pdf](docs/REPORT.pdf)** - Complete PDF project report with all 58 indexed figures, schematics, and build logs.
* **[images/](images/)** - Catalog of 22 hardware tools & components.
* **[schematics/](schematics/)** - 5 High-resolution engineering schematics & architecture diagrams (300 DPI).
* **[docs/](docs/)** - 30 Step-by-step fabrication & testing photos.
* **[PRD.md](PRD.md)** - Product Requirements Document.
* **[REVIEW.md](REVIEW.md)** - Architectural & Signal Integrity Review.
* **[CHANGELOG.md](CHANGELOG.md)** - Version history and roadmap notes.

---

## Ekosistem Riset & Pengembangan ZZLUXORA (4 Repositori Terhubung)

Proyek ini merupakan modul perangkat keras penerima dari ekosistem riset terintegrasi **ZZLUXORA**:

| Komponen | Repositori | Peran & Deskripsi |
|---|---|---|
| **Hardware Node** | [**`zzdevxx/esp32-artnet-dmx`**](https://gitlab.com/zzdevxx/esp32-artnet-dmx) *(Repo Ini)* | Prototipe perangkat keras konverter nirkabel Art-Net ke DMX512 berbasis ESP32 Dual-Core (FreeRTOS SMP Core 0 DMX / Core 1 WiFi), transceiver RS-485 MAX485, LCD 16x2 I2C, dan boks fabrikasi Box X4 DIY. |
| **Software Konsol** | [**`zzdevxx/zzluxora`**](https://github.com/zzdevxx/zzluxora) | Perangkat lunak konsol pencahayaan panggung cerdas (Python 3.10+, PySide6/Qt6, NumPy STFT/MIR Core Engine, grandMA3 style mixer 513 fader, 2D/3D stage visualizer, Art-Net 4 DMX512 UDP transmitter). |
| **Library Fixture** | [**`zzdevxx/zz-fixture`**](https://github.com/zzdevxx/zz-fixture) | Katalog profil fixture pencahayaan `.qxf` & `.zfx`, showfile template, serta skema parameter DMX 3-8 channel yang sinkron dengan engine ZZLUXORA. |
| **Naskah & Riset** | [**`zzdevxx/zzluxora-thesis`**](https://gitlab.com/zzdevxx/zzluxora-thesis) | Naskah akademik skripsi S1 Teknik Komputer FT UNNES, pemodelan matematis STFT Hann & Russell 2D, protokol uji lapangan 41-kolom, instrumen evaluasi (SUS & Kesesuaian), serta draf ilmiah Bab 1-5 lengkap. |
| **Portal Unduhan** | [**`zzdree.my.id/zzluxora/`**](https://zzdree.my.id/zzluxora/) · [**`zzdree.my.id/home`**](https://zzdree.my.id/home) | Halaman portal rilis resmi ZZLUXORA v10.1 (`ZZLUXORA-Setup-10.1.0.exe`), simulator interaktif RGBW DMX512 ([`zzdevxx/zzluxora-download`](https://github.com/zzdevxx/zzluxora-download)), serta portofolio & indeks proyek di [`zzdree.my.id/home`](https://zzdree.my.id/home). |

---

## Quick Navigation

- [Key Features](#key-features)
- [Hardware & Bill of Materials (BOM)](#hardware--bill-of-materials-bom)
- [Schematics & Pinout Wiring](#schematics--pinout-wiring)
- [Fabrication & Assembly Summary](#fabrication--assembly-summary)
- [Firmware & Dual-Core Architecture](#firmware--dual-core-architecture)
- [Quick Start: Flashing the Firmware](#quick-start-flashing-the-firmware)
- [WiFi Setup via Captive Portal](#wifi-setup-via-captive-portal)
- [Universal Software Compatibility](#universal-software-compatibility)
- [Test Results & Performance](#test-results--performance)
- [Firmware v6 dan Rencana Kontribusi](#firmware-v6-dan-rencana-kontribusi)
- [Message to Makers & Forkers](#message-to-makers--forkers)
- [License & Credits](#license--credits)

---

## Key Features

- **FreeRTOS Dual-Core SMP Engine:**
  - **Core 0 (Dedicated DMX):** Generates strict USITT DMX512-A serial timing (Break $\ge 88\,\mu\text{s}$, MAB $\ge 8\,\mu\text{s}$) with a **43.07 Hz nominal refresh** (period $23220\,\mu\text{s}$). Pacing uses an absolute `esp_timer` deadline, so the average period is stable; per-frame jitter is bounded by the 1 ms FreeRTOS tick and has not yet been measured with an oscilloscope.
  - **Core 1 (Networking & UI):** Handles Art-Net UDP (Port 6454), Captive Portal DNS (Port 53), HTTP WebServer (Port 80), and NVS flash storage.
- **Atomic Triple-Buffering (Lock-Free Memory Exchange):**
  - Thread-safe pointer swapping between `tx`, `ready`, and `rx` buffers protected by an atomic spinlock (`portENTER_CRITICAL`), with each buffer exclusively owned by one role (transmit / ready / receive). A writer never touches a buffer being transmitted, totally eliminating frame tearing and stage light flicker.
- **Smart Captive Portal (Auto Pop-up):**
  - When disconnected from WiFi, the node automatically broadcasts an Access Point (`ARTNET-DMX` at `192.168.4.1`). Connecting with any smartphone (Android/iOS) or PC instantly opens the web setup portal.
- **11-State Machine 16x2 LCD Display:**
  - Real-time status display with differential I2C rendering: Booting animation, WiFi status, connected IP, and live Art-Net packet counter (FPS).
- **10-Second Fail-Safe Blackout:**
  - Automatically blacks out all 512 DMX channels if the host lighting software stops broadcasting for >10 seconds, protecting stage fixtures from overheating.
- **Rugged Box X4 DIY Enclosure:**
  - Compact, road-ready ABS plastic case with metal 3-pin XLR female chassis socket and top-mounted blue LCD screen.

---

## Hardware & Bill of Materials (BOM)

Total estimated cost to build this module is under **\$10 / Rp 150.000**. Here are all 22 parts and tools:

| No | Component / Tool | Specification & Details | Purpose |
|:--:|:---|:---|:---|
| 1 | **ESP32 DevKit V1** | 30-Pin, Dual-Core 240MHz, 520KB SRAM | Main MCU & WiFi Engine |
| 2 | **MAX485 Module** | 5V TTL to RS-485 Differential Transceiver | Converts UART TX to DMX512 |
| 3 | **LCD 16x2 + I2C** | Blue Backlight, PCF8574 Backpack (`0x27`) | Real-time Status Display |
| 4 | **XLR 3-Pin Female Socket** | Round Metal Panel-Mount Chassis | DMX Cable Output Socket |
| 5 | **Box X4 Enclosure** | Black Matte ABS ($120 \times 85 \times 40\text{ mm}$) | Road-ready Protective Casing |
| 6 | **Perfboard / Rawboard** | Single-Sided Matrix PCB ($50 \times 70\text{ mm}$) | Circuit Board Base |
| 7 | **Pin Headers** | 2.54mm Pitch Male & Female Strips | Modular Socket for ESP32 & MAX485 |
| 8 | **DuPont Jumper Wires** | AWG 24-26 Multi-Color Wires | Internal Power & Signal Wiring |
| 9 | **USB to Micro-USB Cable** | High-Quality Copper Data Cable (1.0m) | 5V Power Supply & Flashing |
| 10 | **Solder Wire** | 60/40 Rosin Core Tin (0.8mm) | Electrical Soldering |
| 11 | **Soldering Iron** | 60W Adjustable Temperature Ceramic | Tool for Soldering |
| 12 | **Desoldering Pump** | Manual Aluminum Solder Sucker | Solder Cleaning & Fixes |
| 13 | **Digital Multimeter** | Voltage, Continuity Buzzer & Resistance | Short-Circuit & Rail Verification |
| 14 | **Breadboard 830 Points** | Solderless Prototyping Breadboard | Testing Circuit Before Assembly |
| 15 | **Side Wire Cutters** | Precision Flush Cutters | Trimming Header Pins & Wires |
| 16 | **Step Drill Bit** | Titanium Nitride HSS 4–22mm Cone | Drilling XLR Socket Hole on Box X4 |
| 17 | **Precision Screwdrivers** | Phillips (+) & Flathead (-) | Fastening XLR & Box Screws |
| 18 | **3m DMX XLR Cable** | 120-Ohm Shielded Twisted Pair | Signal Transmission to Lights |
| 19 | **Host Laptop (Acer Swift 3)**| Windows 11 / Linux Host Running QLC+ | Art-Net Software Controller |
| 20 | **PAR LED 54 Fixtures** | 54x3W RGBW Stage Wash Lights | Physical DMX Actuation Load |
| 21 | **Soldering Flux Paste** | Rosin Soldering Flux Grease Paste | Clean & High-Quality Solder Joints |
| 22 | **Craft Scissors** | Sharp Stainless Steel Scissors | Cable & Heat-Shrink Trimming |

*(All component photos are accessible in the [`images/`](images/) folder and indexed in [`REPORT.pdf`](docs/REPORT.pdf)).*

---

## Schematics & Pinout Wiring

### Pinout Connection Table

```text
+-------------------+--------------------+------------------------+-----------------------+
| Source Pin        | Source Label       | Target Component       | Target Pin            |
+-------------------+--------------------+------------------------+-----------------------+
| ESP32 DevKit V1   | VIN (5V)           | MAX485 Module          | VCC (5V)              |
| ESP32 DevKit V1   | GND                | MAX485 Module          | GND                   |
| ESP32 DevKit V1   | GPIO 4 (D4)        | MAX485 Module          | DE & /RE (Tied HIGH)  |
| ESP32 DevKit V1   | GPIO 17 (TX2)      | MAX485 Module          | DI (Data In)          |
+-------------------+--------------------+------------------------+-----------------------+
| MAX485 Module     | Pin A (Data +)     | XLR 3-Pin Female       | Pin 3 (DMX Data +)    |
| MAX485 Module     | Pin B (Data -)     | XLR 3-Pin Female       | Pin 2 (DMX Data -)    |
| MAX485 Module     | Pin GND (Shield)   | XLR 3-Pin Female       | Pin 1 (DMX Ground)    |
+-------------------+--------------------+------------------------+-----------------------+
| ESP32 DevKit V1   | VIN (5V)           | I2C LCD 16x2 Display   | VCC (5V)              |
| ESP32 DevKit V1   | GND                | I2C LCD 16x2 Display   | GND                   |
| ESP32 DevKit V1   | GPIO 21 (D21)      | I2C LCD 16x2 Display   | SDA                   |
| ESP32 DevKit V1   | GPIO 22 (D22)      | I2C LCD 16x2 Display   | SCL                   |
+-------------------+--------------------+------------------------+-----------------------+
```

### Available Schematics (in [`schematics/`](schematics/))
* **[01_system_block_diagram.png](schematics/01_system_block_diagram.png)** - End-to-end signal flow from lighting software to ESP32 receiver, MAX485 driver, and stage PAR LEDs.
* **[02_esp32_max485_wiring_schematic.png](schematics/02_esp32_max485_wiring_schematic.png)** - Complete wiring schematic between ESP32 DevKit V1, MAX485 transceiver, I2C LCD, and 3-pin XLR socket.
* **[03_dmx512_timing_diagram.png](schematics/03_dmx512_timing_diagram.png)** - DMX512-A frame waveform at 250 kbps (Break >= 88us, MAB >= 8us, Start Code 0x00, 512 channels, 43.07 Hz nominal).
* **[04_freertos_dual_core_architecture.png](schematics/04_freertos_dual_core_architecture.png)** - Task separation between Core 0 (Real-Time DMX Generation) and Core 1 (Networking & Web UI) via Lock-Free Triple Buffering.
* **[05_lcd16x2_state_machine_flowchart.png](schematics/05_lcd16x2_state_machine_flowchart.png)** - State machine transition diagram for LCD 16x2 status indicators, auto-recovery, and blackout modes.

---

## Fabrication & Assembly Summary

The complete step-by-step physical build process (with 30 photos in [`docs/`](docs/)) consists of 4 main phases:

1. **Breadboard Prototyping & Testing:** Validating UART2 DMX transmission and I2C LCD address (`0x27`).
2. **Box X4 Enclosure Machining:** Drilling front panel hole with a step drill bit (4–22mm) for the round XLR 3-pin female chassis and rectangular top cutout for LCD 16x2.
3. **Perfboard Soldering & Internal Wiring:** Soldering header sockets, routing 5V power rails, hooking up MAX485 DE/RE pins to GPIO 4, and attaching XLR pins (1: GND, 2: Data-, 3: Data+).
4. **Final Assembly & Bench Testing:** Fastening the PCB inside Box X4 with screws, closing the lid, and connecting to stage lighting fixtures for live actuation.

---

## Firmware & Dual-Core Architecture

The production firmware source [`firmware/artnet_dmx_v5.txt`](firmware/artnet_dmx_v5.txt) is optimized for low-latency stage performance:

```cpp
// Dedicated DMX512 transmission task pinned to Core 0 (hard real-time loop)
static const uint32_t DMX_PERIOD_US = 23220; // 43.07 FPS nominal (512 Channel Frame)
static const uint8_t zeroFrame[512] = {0};

void DMXCoreTask(void *pvParameters) {
  for (;;) {
    uint64_t frame_start_us = esp_timer_get_time();

    // Pastikan driver hanya aktif jika sudah pernah menerima paket valid
    if (hasReceivedFirstPacket) {
      digitalWrite(DMX_EN_PIN, HIGH);
    } else {
      digitalWrite(DMX_EN_PIN, LOW); // High-Z sampai software FOH online
    }

    // 1. Cek ketersediaan frame baru dari Core 1 secara atomik
    if (dmx_new_frame_ready) {
      portENTER_CRITICAL(&dmx_mux);
      // Tukar buffer TX dengan Ready Buffer secara instan (<20 ns)
      uint8_t* temp = dmx_tx_buffer;
      dmx_tx_buffer = dmx_ready_buffer;
      dmx_ready_buffer = temp;
      dmx_new_frame_ready = false;
      portEXIT_CRITICAL(&dmx_mux);
    }

    // 2. Pembangkitan Sinyal Break DMX512 (96000 Baud = 93.75 us Low, 20.83 us MAB High)
    Serial2.updateBaudRate(96000);
    Serial2.write((uint8_t)0);
    Serial2.flush();

    // 3. Transmisi Start Code 0x00 & 512 Slot Data DMX pada 250000 Baud 8N2
    Serial2.updateBaudRate(250000);
    Serial2.write((uint8_t)0); // NULL Start Code

    // Proteksi Blackout Fail-Safe (Padamkan jika > 10 detik tanpa paket Art-Net valid)
    if (!hasReceivedFirstPacket || (millis() - lastArtNetTime > 10000)) {
      Serial2.write(zeroFrame, 512); // Transmisi blok cepat
    } else {
      Serial2.write(dmx_tx_buffer, 512);
    }
    Serial2.flush();

    // 4. Kompensasi Waktu Presisi & Watchdog Feeder
    int64_t elapsed_us = (int64_t)(esp_timer_get_time() - frame_start_us);
    int64_t wait_us = (int64_t)DMX_PERIOD_US - elapsed_us;

    if (wait_us > 1500) {
      vTaskDelay(pdMS_TO_TICKS(wait_us / 1000));
    } else {
      vTaskDelay(1); // Wajib: 1-tick yield agar IDLE0 task mereset Task Watchdog (TWDT)
    }
  }
}
```

---

## Quick Start: Flashing the Firmware

### Metode 1: 1-Click Flash Otomatis (Rekomendasi Cepat)
1. Hubungkan ESP32 DevKit V1 ke laptop menggunakan kabel data Micro-USB.
2. Pastikan Device Manager menunjukkan port USB-serial board ESP32 yang benar. Jalankan flasher dengan port yang sudah Anda verifikasi:
   ```powershell
   .\tools\flash.bat -Port COMx
   ```
   Ganti `COMx` dengan port ESP32 yang Anda pastikan sendiri di Device Manager. Skrip membangun source txt aktif (`firmware/artnet_dmx_v5.txt`, disalin menjadi sketch di folder staging) di direktori build terisolasi, memeriksa artefak, lalu berhenti jika port tidak terdaftar. Skrip tidak memilih port secara otomatis.

### Metode 2: Kompilasi Manual via Arduino IDE 2.x
1. Install **[Arduino IDE 2.x](https://www.arduino.cc/en/software)**.
2. Pada *Settings*, tambahkan URL Boards Manager:
   ```text
   https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json
   ```
3. Install package **`esp32 by Espressif Systems`** via Boards Manager.
4. Install library **`LiquidCrystal_I2C` versi 2.0.0** (garis bawah, tanpa spasi; maintainer Martin Kubovcik, `architectures=all`) via Library Manager. Jangan install `LiquidCrystal I2C` 1.1.2 dengan spasi pada nama: metadata library itu hanya `avr` sehingga Arduino IDE menandainya tidak kompatibel dengan board ESP32.
5. Salin sketch kanonis ke sketchbook Arduino IDE dengan nama folder yang sama dengan nama sketch, lalu buka salinan itu di IDE:
   ```powershell
   .\tools\sync_to_arduino_ide.ps1
   ```
   Skrip menyalin source txt aktif ke `Documents\Arduino\artnet_dmx_final\artnet_dmx_final.ino` (di mesin ini di bawah `OneDrive\Documents\Arduino`) dan berhenti jika salinan sketchbook berbeda dari repo, kecuali dijalankan dengan `-Force`. Cara manual tanpa script juga bisa: buka `firmware/artnet_dmx_v5.txt` di editor teks seperti Notepad++, salin semua, lalu tempel semua ke sketch baru di Arduino IDE. Repo tidak menyimpan berkas `.ino`; jangan mengedit salinan sketchbook sebagai sumber.
6. Sambungkan ESP32 ke PC, pilih board **`DOIT ESP32 DEVKIT V1`** dan port COM USB-serial board tersebut (bukan port Bluetooth). Berkas `artnet_dmx_vN.txt` adalah arsip snapshot dan tidak dibuka/dibuild langsung oleh Arduino IDE.

---

## WiFi Setup via Captive Portal

1. Power on the module.
2. On your phone or laptop, connect to the WiFi network: **`ARTNET-DMX`**.
3. A web configuration portal will automatically open (or navigate to `http://192.168.4.1`).
4. Click **Scan WiFi**, pick your stage WiFi router, and type its password. The node listens on **Art-Net Net 0, Sub-Net 0, Universe 0 only** (Port-Address `0x0000`).
5. Click **Save & Connect**. The node will reboot and join your stage network. The LCD will display its newly assigned IP address!

---

## Universal Software Compatibility

The node accepts standard **Art-Net 4 DMX packets (OpCode `0x5000`) on UDP Port 6454** and applies only **Port-Address 0** (Net 0, SubUni 0); packets for any other universe are silently dropped. Send your console output to Universe 0.

* **[QLC+](https://www.qlcplus.org/):** Go to *Inputs/Outputs* ➔ Select *ArtNet* output plugin ➔ Enter Node IP or Broadcast `255.255.255.255`.
* **[grandMA3 onPC](https://www.malighting.com/):** Go to *Menu* ➔ *Network* ➔ *DMX Protocols* ➔ *Art-Net* (Enabled).
* **[Resolume Arena](https://resolume.com/):** Go to *Preferences* ➔ *DMX* ➔ Add Lumiverse ➔ Target Node IP.
* **[TouchDesigner](https://derivative.ca/):** Use `DMX Out CHOP` in Art-Net mode.
* **[ZZLUXORA](https://zzdree.my.id/zzluxora/):** Automated audio-reactive lighting control console ([GitHub `zzdevxx/zzluxora`](https://github.com/zzdevxx/zzluxora)).

---

## Test Results & Performance

| Metric | Target Requirement | Test Result | Status |
|:---|:---:|:---:|:---:|
| **DMX Refresh Rate** | $40 - 44\text{ Hz}$ | **$43.07\text{ Hz}$ nominal (period $23220\,\mu\text{s}$)** | Computed, pending measurement |
| **Serial Timing Jitter** | $< 1.0\,\mu\text{s}$ | **Not measured** (bounded by 1 ms FreeRTOS tick) | Pending FASE 6 |
| **WiFi UDP Latency** | $< 20\text{ ms}$ | **$1.8 - 4.2\text{ ms}$ (30m range)** | Pass |
| **Fail-Safe Blackout** | $10\text{ seconds}$ | **10.0s Auto Blackout Trigger** | Pass |
| **Current Consumption**| $< 500\text{ mA}$ | **$180\text{ mA}$ @ 5V DC** | Pass |

---

## Firmware v5 dan Rencana Kontribusi

> **Status firmware:** Versi aktif adalah v5 di `firmware/artnet_dmx_v5.txt` (source yang sama dengan v6 lama, dinomori ulang pada 8 Desember 2026 setelah v5 lama yang buggy dihapus). Repo menyimpan source dalam txt; untuk Arduino IDE, salin semua isi txt ke sketch baru lalu Verify dan Upload. Source v5 lulus compile dengan ESP32 core 3.3.12 dan 4.0.0; flash fisik manual (sketch kosong pembersih terlebih dahulu, lalu source ini), boot LCD, dan uji QLC+ yang menyalakan PAR terverifikasi pada hardware pada 8 Desember 2026. Bentuk sinyal DMX terukur belum diverifikasi dengan instrumen.

Ide fitur untuk revisi setelah v5:
1. **sACN (ANSI E1.31) Protocol Support** alongside Art-Net 4.
2. **Multi-Universe Outputs (2–4 XLR Ports)** using ESP32 UART/RMT peripherals.
3. **Bidirectional RDM (ANSI E1.20)** for remote fixture configuration and sensor telemetry.
4. **Hardwired PoE Ethernet (W5500 / LAN8720)** for stadium/arena setups.
5. **Web OTA Firmware Update (Drag & Drop .bin)**.
6. **OLED SSD1306 Graphic Display & NeoPixel RGB Status Indicators**.
7. **Standalone DMX Scene Recorder & Playback** without needing a PC.

---

## Message to Makers & Forkers

* **Feel free to DIY build this node:** All schematics, BOM, and step-by-step photos are provided under the Apache-2.0 license.
* **Feel free to fork & extend v6:** Build custom KiCad SMD PCBs, 3D-printed enclosures, or multi-port nodes. We'd love to see your prototypes!

---

## License & Credits

* **Author:** **Andreas Restuawanta Christwara** ([@zzdevxx](https://github.com/zzdevxx))
* **Institution:** Universitas Negeri Semarang (UNNES), Computer Engineering.
* **Academic Reference:** Part of Bachelor's Thesis research in Intelligent Stage Lighting Automation.
* **License:** Distributed under the **[Apache License 2.0](LICENSE)**. Free for commercial, personal, and educational use with attribution and NOTICE preservation.

---

<div align="center">
  <b>If you find this project helpful, give it a star on GitHub.</b><br/>
  <i>Built for Stage Lighting Designers, DIY Makers, and Engineers Worldwide.</i>
</div>
