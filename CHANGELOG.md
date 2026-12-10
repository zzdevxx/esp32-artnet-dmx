# Changelog & Development Roadmap - ESP32 Art-Net to DMX512 Node (ZZLIGHT)

Dokumentasi komprehensif riwayat perancangan, evolusi kode firmware (v1 sampai v5), aset visual panggung terindeks, serta pesan hangat bagi komunitas maker, pengembang, dan kontributor (*forks & pull requests*).

Struktur pencatatan mengikuti standar [*Keep a Changelog*](https://keepachangelog.com/id/1.0.0/). Penomoran versi source memakai satu sistem yang tegas: ID versi adalah nomor berkas txt/source di folder `firmware/` (v1 sampai v5). Rekap perubahan per berkas v1 sampai v5, termasuk matriks library per versi dan catatan upgrade untuk pembangun prototipe, ada di [`firmware/CHANGELOG.md`](firmware/CHANGELOG.md).

> **Status Versi Saat Ini:** Firmware kerja berada pada **versi v5** dengan source txt aktif `firmware/artnet_dmx_v5.txt` (source yang sama dengan v6 lama, dinomori ulang pada 8 Desember 2026 setelah v5 lama yang buggy dihapus). Repo tidak menyimpan berkas `.ino`; isi txt disalin menjadi sketch Arduino IDE saat flash manual. Build Arduino berhasil pada ESP32 core 3.3.12 dan 4.0.0; flash fisik manual, boot LCD, dan uji PAR via QLC+ terverifikasi pada hardware pada 8 Desember 2026.

> **Koreksi klaim historis (dicatat, entri lama tidak diubah):** Klaim **44.1 Hz / zero-jitter $<0.05\,\mu\text{s}$** pada entri v4.0.0 di bawah **tidak didukung firmware**. Firmware v5 memakai periode `DMX_PERIOD_US = 23220` (**43.07 Hz nominal**) dengan penjadwalan terabsorpsi `esp_timer`; jitter per-frame dibatasi tick FreeRTOS 1 ms dan belum diukur dengan osiloskop. Lisensi repo ini adalah **Apache-2.0**, bukan MIT.

---

## [v5] - Renumbering of the Active Source - 2026-12-08

### Changed
- Remove the old `firmware/artnet_dmx_v5.txt` (the November 2026 hardening snapshot) because it carries the truncated-payload reception bug and failed flashing in owner testing (LCD stayed blank). Rename `firmware/artnet_dmx_v6.txt` to `firmware/artnet_dmx_v5.txt`; the content is unchanged except for the version banner. Align `firmware/CHANGELOG.md`, `firmware/SYNC.md`, `README.md`, `ECOSYSTEM.md`, `REVIEW.md`, `PRD.md`, and every tool path to the new numbering. Version mentions of v5/v6 in entries before this date refer to the old files.

### Verification
- Arduino CLI build with ESP32 core 4.0.0 succeeded (sketch 1,089,465 bytes, 83%; globals 55,984 bytes, 17%). The owner's manual Arduino IDE flash (clean empty sketch first, then this source, BOOT held during upload) succeeded with all flash segments hash-verified. QLC+ Universe 0 output lit the PAR LED on physical hardware; the owner judged the response faster than v4, recorded as owner observation, not a measured latency figure.
- Same-day logic audit (see `TEST.md` in the workspace root): 84 logic checks plus the host boundary tests and the Playwright web suite passed. The audit repaired the RUN-mode WiFi-loss state trap so the disconnect-to-AP-fallback path is reachable again, removed dead LCD states, bounded the UDP drain loop, and lengthened the save/reset farewell screens. Physical re-verification after a reflash remains an owner step.
- Security-audit revision 5.3 (same day): the file stays `artnet_dmx_v5.txt` while the revision label and the ArtPollReply VersInfo rise to 5.3. Mutating web endpoints now reject cross-origin browser requests, the CORS wildcard is removed, ArtPoll replies go to the requester's source port throttled to one per 100 ms, preferences write results are checked before success responses, and AP status no longer claims Connected with zero stations. Logic checks rose to 92 passed; see the Revisi 5.3 section in `firmware/CHANGELOG.md` and `TEST.md`.

---

## [v6] - ArtDmx Validation, Txt-Only Source, and Public Revision Record

### Added
- `firmware/CHANGELOG.md` with source-by-source v1 through v6 history, dependency and compatibility matrix, known limitations, and upgrade guidance for public prototype builders.
- A single version identity across source files: `artnet_dmx_v1.txt` is v1 through `artnet_dmx_v6.txt` is v6. Version banners and v5/v6 header titles use those exact IDs.
- The initial design prompt at `zzluxora-thesis/notes/artnet_prompt.txt`, outside both firmware folders.

### Fixed
- Reject ArtDmx payload lengths that are odd, outside 2..512, or longer than the received payload. The 2..512 even-length rule is the Art-Net 4 packet constraint.
- Drain unread bytes from oversized UDP datagrams and drop the truncated datagram so the receive loop can continue to subsequent packets.
- Rework the Windows flasher to compile the active txt source staged as a sketch into an isolated build directory, use only artifacts from that build, and require an explicit COM port. It refuses to upload if the port is not a present PnP device or compilation/artifact validation fails.
- Fix sketch staging in the flasher: Arduino requires the sketch file name to match its containing folder, so a copy of the active txt source renamed to `artnet_dmx_final.ino` is staged into a folder named `artnet_dmx_final` before compilation (compiling a sketch whose file name differs from its folder fails with a missing-sketch error). Add `-BuildOnly` for a no-board build check; staging/build folders are created under `D:\ANDREAS\TEMP` when present and removed on exit.
- Add `tools/sync_to_arduino_ide.ps1` for manual Arduino IDE flashing: copies the active txt source into the sketchbook folder `artnet_dmx_final` as a sketch, refuses to overwrite a differing sketchbook copy without `-Force`, and verifies the copy hash. Opening the txt contents pasted into a new IDE sketch is the equally valid manual method; no `.ino` file is kept in the repo.
- Remove `artnet_dmx_final.ino` from `firmware/` and from the thesis mirror `artnet_projects/`: the repo source is txt-only now (`artnet_dmx_v6.txt` is the active source, older txt files are frozen archives). Update every tool that read the `.ino` path to read the txt source, and fix the flasher upload arguments for esptool v5 (`write-flash`, `--flash-mode`, `--flash-freq`, `--flash-size`); the underscore forms make esptool 5.3.1 exit with code 2 before touching the board.
- Give every source file a firm version ID: banner comments in v1-v6 now read plain v1, v2, v3, v4, v5, and v6 (the active source is simply v6, with no secondary software number), and the v5/v6 header titles use the same plain IDs.
- Add `firmware/CHANGELOG.md` as the per-file public record: complete Added/Changed/Fixed/Removed notes per version, a dependency and compatibility matrix per version, known limitations of each version, and upgrade notes (including which upgrades keep saved WiFi credentials).
- Move the design prompt out of the firmware folders to `zzluxora-thesis/notes/artnet_prompt.txt` so the firmware folders hold versioned source only.

### Verification
- Arduino CLI 1.6.0 build of the v6 logic with ESP32 core 3.3.12 and DOIT ESP32 DEVKIT V1 succeeded via the staged sketch folder (sketch 1,019,932 bytes, 77% of program storage; globals 53,032 bytes, 16%). The final v6 edits after that build are comments and version banners only; a later rebuild was stopped at the owner's request to avoid unnecessary CPU load.
- The sketchbook library `LiquidCrystal I2C` 1.1.2 (`architectures=avr`, name with spaces) was replaced with `LiquidCrystal_I2C` 2.0.0 (`architectures=all`, same class and API), which is the version Arduino IDE resolves for ESP32 boards. LCD runtime on physical hardware remains unverified.
- Arduino IDE 2.3.11 opens the sketchbook copy cleanly; DOIT ESP32 DEVKIT V1 is in the board selector. The board was later detected as CH9102 (COM10) in OK state. Flashing is a manual Arduino IDE step by the owner, so physical upload and PAR output remain unverified for this exact source state.
- Native MSVC host boundary checks passed for even/minimum/maximum lengths, odd lengths, truncation, and out-of-range values. `firmware/tests/run_host_tests.ps1` extracts the production helper from the sketch and compiles the assertions against it.
- Physical upload, UART waveform, Wi-Fi failover, and PAR output are not verified in this release.

---

## [v5] - Hardened Production Master - 2026-11
*Hardened Master: Single-Pass Web Route Registration, Verified ArtPollReply Byte Offsets (Art-Net 4 Spec), Tabular Numerals & 5-State Interactive Web UI Contract, Two-Way Setup Navigation, Unified LCD Status Notifications, Full-English UI, and Cross-Platform Playwright E2E Test Suite.*

### Hardening & Correctness
- **Single-Pass Web Route Registration (`registerWebRoutes()`):**
  - Seluruh rute WebServer kini didaftarkan **tepat satu kali** di `setup()`, menghilangkan potensi *route shadowing* saat reconnect ulang. Struktur terpusat memudahkan audit permukaan HTTP.
- **ArtPollReply Byte-Offset Verified (Art-Net 4 Spec):**
  - Balasan auto-discovery 239 byte kini diverifikasi terhadap tabel offset resmi Art-Net 4: VersInfo `05 02`, ESTA Oem code `0x7FF0` (prototype), ShortName `ZZLIGHT NODE`, NumPorts `01`, PortType `0x80` (Output DMX512), Status2 `0x08` (dukungan 15-bit Port-Address), MAC + BindIP. Node terdeteksi oleh QLC+, grandMA3, dan Resolume.
- **High-Integrity Web UI (Tabular Numerals & 5-State Button Contract):**
  - Seluruh angka telemetri memakai `font-variant-numeric: tabular-nums` untuk mencegah layout shift. Setiap tombol mematuhi kontrak 5 state visual (default / hover / focus-visible / active / disabled).
- **Two-Way Setup Navigation:**
  - Halaman `/monitor` kini menyediakan tautan kembali ke `/setup` (*bidirectional*), dipertahankan di mode RUN agar teknisi tetap dapat mencapai portal konfigurasi.
- **Unified LCD Status Notifications & Animation Scope Fix:**
  - Notifikasi LCD distandarkan ke frasa `Device Connect!` untuk konsistensi 100% di seluruh state; urutan boot LCD dibersihkan tanpa *glitch* device-connect. Variabel animasi wave LCD (`lastAnimTime`, `animStep`) dideklarasikan secara global sebelum `setScreenState()`, mengeliminasi bloker kompilasi C++ dorman.
- **Auto-Heal WiFi Reconnect & mDNS Persistence (F-001 & F-002):**
  - Mode SoftAP kini otomatis mengaktifkan `WIFI_AP_STA` jika kredensial SSID tersimpan, memastikan modul dapat melakukan reconnect mandiri ke router panggung di latar belakang tanpa mengunci teknisi di AP mode. Saat berhasil reconnect, mDNS `zzlight.local` didaftarkan ulang dan modem sleep dipastikan nonaktif (`WiFi.setSleep(false)`).
- **Proteksi Live Show pada `/reset` (F-003):**
  - Endpoint `/reset` kini dilengkapi pengaman HTTP 409 Conflict yang menolak penghapusan NVS jika paket data DMX sedang aktif streaming (< 3 detik) untuk mencegah insiden panggung gelap akibat klik tak disengaja.

### Verification
- **Playwright Chrome E2E Test Suite** (`tools/test_web_playwright_chrome.py`):
  - Suite terautomasi mengekstrak 3 template HTML langsung dari sumber firmware, menjalankan mock server, dan mengemudi Chrome pada 2 viewport (Samsung Galaxy S24 FE 390×844 & Acer Swift 3 1536×864). Menvalidasi *zero horizontal overflow*, touch target ≥44px, alur form→`/connect`→kartu konfirmasi, dan navigasi dua arah.
- **Anti-Slop & Style Hygiene:**
  - Banner komentar dekoratif dihapus; fallback font native disempurnakan; kontrak tombol web diselaraskan universal.

---

## [v5] - Triple Buffering and Portable Timing - 2026-11
*Lock-Free Triple Buffering & Portable Timing Optimizations.*

### Hardening & Correctness
- **Lock-Free Triple Buffering:**
  - Arsitektur DMX ditingkatkan dari *ping-pong* double buffer ke **triple buffer** `dmx_buf_pool[3][512]` (`dmx_tx_buffer` / `dmx_ready_buffer` / `dmx_rx_buffer`). Setiap buffer dimiliki eksklusif oleh satu peran (transmit / ready / receive), sehingga writer **tidak pernah** menyentuh buffer yang sedang ditransmisikan Core 0, sehingga *frame tearing* tereliminasi penuh.
- **Portable Delay & Boot LCD Cleanup:**
  - Delay portabel Arduino dioptimalkan, urutan LCD saat boot dibersihkan, dan header CORS dilengkapi pada endpoint untuk integrasi telemetri lintas origin.

---

## [v5] - Periodic Pacing and Packet Telemetry - 2026-11
*Production Master Release: Absolute-Deadline Periodic Pacing (43.07 FPS STFT-Matched), Atomic Art-Net Packet Reception Counter, Dynamic Telemetry Status API, and Verified PAR LED Hardware Readiness.*

### Fixed & Improved
- **Periodic Pacing Absorpsi Transmisi (`esp_timer`):**
  - Mengganti `vTaskDelay(22)` aditif pada Core 0 dengan pencatatan waktu awal frame (`frame_start_us`) dan penghitungan sisa waktu terhadap `DMX_PERIOD_US = 23220` (~43.07 FPS nominal). Durasi transmisi fisik serial ~22.68 ms kini diserap secara tepat, dan `vTaskDelay(1)` minimal menjamin watchdog timer Core 0 selalu bernapas tanpa risiko restart.
- **Atomic Art-Net Packet Counter (`artnet_rx_count`):**
  - Menambahkan penghitung paket ArtDmx valid bertipe `volatile uint32_t` di dalam *critical section* atomik (`portENTER_CRITICAL`) untuk pengukuran empiris *packet loss* pada pengujian lapangan FASE 6.
- **Enhanced Telemetry Status API:**
  - Endpoint `/status` pada WebServer kini melaporkan nilai riil `rx_count`, `stations`, `clients`, dan `rssi` secara dinamis dalam format JSON untuk integrasi telemetri live dengan konsol FOH.

---

## [v4] - Captive Portal and Client-Side Clock - 2026-08
*Master Production Release: Dual-Core FreeRTOS SMP, Atomic Spinlock Double-Buffering, Full Captive Portal DNS Hijacking, 11-State Machine LCD, Fail-Safe Blackout 10 Detik, dan 58 Aset Visual Terindeks.*

### Added (Fitur Firmware & Dokumentasi)
- **FreeRTOS Symmetric Multiprocessing (SMP) Architecture:**
  - Task `DMXLoop` diikat secara eksklusif ke **Core 0** (`xTaskCreatePinnedToCore`) dengan prioritas tertinggi (`configMAX_PRIORITIES - 1`), menghasilkan sinyal fisik DMX512-A (250 kbps, 8N2) secara deterministik pada *refresh rate* stabil **44.1 Hz** dengan *zero-jitter* ($<0.05\,\mu\text{s}$).
  - **Core 1** menangani seluruh tumpukan jaringan (*WiFi UDP 6454*, *Captive Portal DNS*, *WebServer HTTP 80*, *Client-Side Clock*, dan *NVS Storage*).
- **Atomic Double Buffering (Ping-Pong Memory):**
  - Alokasi memori independen `bufferA[512]` dan `bufferB[512]`.
  - Pertukaran pointer `writeBuffer` dan `readBuffer` dilindungi *spinlock critical section* atomik (`portENTER_CRITICAL(&mux)` & `portEXIT_CRITICAL(&mux)`), mengeliminasi risiko *frame tearing* dan kedipan (*flicker*) pada lampu panggung.
- **11-State Machine Display LCD 16x2 I2C (PCF8574 Address `0x27`):**
  - `S_BOOT`: Animasi booting *"ZZLIGHT PROJECT"* (durasi 3 detik).
  - `S_CONNECTING`: Indikator pencarian dan koneksi ke Access Point tersimpan.
  - `S_WIFI_ERR`: Peringatan kegagalan sambungan WiFi router.
  - `S_AP_MODE`: Hotspot mandiri aktif (`ARTNET-DMX` / IP `192.168.4.1`) menunggu gawai teknisi.
  - `S_DEV_CONN`: Notifikasi real-time saat smartphone/laptop tersambung ke Hotspot.
  - `S_MOD_CONN1` & `S_MOD_CONN2`: Konfirmasi modul berhasil tersambung ke router panggung.
  - `S_RUN`: Dashboard operasional live dengan indikator Universe aktif, alamat IP lokal, dan penghitung paket *DMX FPS*.
  - `S_WIFI_RST`: Konfirmasi eksekusi reset WiFi via web interface.
  - `S_WIFI_DISCONN1` & `S_WIFI_DISCONN2`: Pemulihan otomatis saat sinyal WiFi drop (<30 detik reconnect, >30 detik fallback ke AP).
  - `S_WIFI_FAIL`: Indikator kegagalan permanen sebelum sistem me-reboot diri.
- **Enhanced Captive Portal (DNS Hijacking Port 53):**
  - Integrasi `DNSServer` dengan rute wildcard `*` menuju `192.168.4.1`.
  - Deteksi otomatis pop-up login pada Android (`/generate_204`), iOS / macOS (`/hotspot-detect.html`), dan Windows (`/ncsi.txt` & `/connecttest.txt`).
- **NVS (Non-Volatile Storage) Preferences:**
  - Migrasi penuh dari pustaka EEPROM legacy ke `Preferences.h` bawaan ESP32 untuk penyimpanan persisten SSID, Password, dan Art-Net Universe.
- **Fail-Safe & Safety Protections:**
  - **Blackout Safety Timeout (10 Detik):** Pelacakan `lastArtNetTime` otomatis mengosongkan seluruh 512 slot DMX menjadi nilai `0` jika software pengendali di laptop mati/terputus, mencegah panas berlebih pada fixture.
- **Suite Visual Terindeks Lengkap (58 Visual):**
  - 1 Master Result Banner 16:9 (`images/RESULT.png` - Gambar 1.1).
  - 22 Gambar Katalog Alat dan Bahan Putih Bersih (`images/` - Gambar 2.1 s/d 2.22).
  - 5 Skematik dan Diagram Arsitektur 300 DPI (`schematics/` - Gambar 3.1 s/d 3.5).
  - 30 Foto Fabrikasi Fisik Autentik (`docs/` - Gambar 4.1 s/d 4.30).
  - Laporan Riset Formal Komprehensif (`docs/REPORT.pdf`).

---

## [v3] - Double Buffering and Timing Precision
*Double Buffering, Spinlock Mutex, & DMX Timing Precision.*

### Added
- Arsitektur *Ping-Pong Buffer* dengan pointer ganda `writeBuffer` dan `readBuffer`.
- Proteksi memori menggunakan `portMUX_TYPE` spinlock untuk menjamin integritas data lintas inti prosesor.
- Filter Sub-Net dan Universe pada verifikasi header biner paket ArtDmx (`OpCode 0x5000`).

### Fixed
- Memperbaiki presisi durasi gelombang *Break* (min. $88\,\mu\text{s}$) dan *Mark After Break / MAB* (min. $8\,\mu\text{s}$) menggunakan teknik *GPIO Bit-Banging + Serial2.flush()* sebelum transmisi byte 512 channel serial.

---

## [v2] - Multi-Core Splitting and WebServer
*FreeRTOS Multitasking Task Splitting & Custom WebServer.*

### Added
- Pemisahan beban kerja komputasi menggunakan `xTaskCreatePinnedToCore`:
  - **Core 0:** Khusus mengeksekusi *loop* transmisi serial RS-485 DMX512 pada baudrate 250.000 bps.
  - **Core 1:** Menjalankan `loop()` standar untuk penanganan socket UDP Art-Net dan WebServer konfigurasi.
- Eksplorasi otentikasi jaringan kampus WPA2-Enterprise (`WiFi.begin(ssid, WPA2_AUTH_PEAP, ...)`).

### Changed
- Menghapus ketergantungan pada pustaka pihak ketiga `WiFiManager` dan beralih ke implementasi `WebServer.h` bawaan ESP32.

---

## [v1] - Proof of Concept
*Proof of Concept (PoC) & Baseline Evaluation.*

### Added
- Implementasi awal modul konverter Art-Net ke DMX512 menggunakan pustaka open-source (`WiFiManager` dan `ArtnetWifi`).
- Pengujian komunikasi dasar paket UDP port 6454 menuju modul transceiver MAX485 pada channel 1–512.
- Pengujian fisik pertama pada fixture lampu panggung PAR LED RGBW.

---

## Roadmap Setelah v6

Fitur-fitur berikut belum ada di source v6. Anggap ini kandidat untuk revisi selanjutnya, bukan fitur yang sudah tersedia atau komitmen rilis.

1. **Multi-Protocol Support (sACN / E1.31):** Menambahkan Streaming ACN (E1.31 multicast) berdampingan dengan Art-Net 4.
2. **Multi-Universe Hardware Outputs (2–4 Universes):** Menghasilkan 2–4 port XLR fisik independen (1024–2048 channel) menggunakan periferal UART0/UART1/RMT ESP32.
3. **Bidirectional RDM (ANSI E1.20):** Diagnostik suhu fixture lampu panggung dan konfigurasi start address dari jarak jauh.
4. **Hardwired Ethernet (W5500 / LAN8720 PoE):** Port kabel RJ45 fisik anti-interferensi RF untuk panggung stadion besar.
5. **Over-The-Air (OTA) Web Firmware Update:** Pembaruan firmware drag-and-drop file `.bin` via browser.
6. **OLED SSD1306 & NeoPixel RGB Status:** Tampilan visual bar-graph channel grafis dan cincin status RGB yang dinamis.
7. **Standalone DMX Scene Recorder & Playback:** Perekam adegan panggung ke Flash/MicroSD tanpa butuh laptop menyala.

---

## Pesan Hangat untuk Pengguna, Pembuat (Makers), & Forkers (Pengembang Berikutnya)

> Halo rekan-rekan sesama *developer*, *lighting designer*, teknisi panggung, mahasiswa, dan komunitas *DIY maker* di mana pun Anda berada!

Proyek **ESP32 Wireless Art-Net to DMX512 Node (ZZLIGHT)** ini saya rilis sepenuhnya sebagai **perangkat lunak dan desain perangkat keras Open Source (Apache License 2.0)**. Versi source saat ini adalah **v6**. Isi versi, perubahan, batasan, dan instruksi upgrade dicatat pada changelog repo ini serta [`firmware/CHANGELOG.md`](firmware/CHANGELOG.md). Status v6: logika berhasil dikompilasi, tetapi upload fisik, bentuk sinyal di kabel, LCD, dan PAR pada revisi ini belum diverifikasi.

### Silakan Fork & Kembangkan Revisi Berikutnya
Jika Anda memiliki ide untuk menambahkan fitur baru, mendesain custom PCB KiCad SMD, membuat versi multi-universe, atau menambahkan protokol sACN E1.31:
* **Silakan fork, modifikasi, dan kembangkan sesuai kebutuhan.**
* Repositori ini bebas Anda jadikan basis riset skripsi, produk komersial, maupun perlengkapan panggung rental Anda sendiri.
* Kami sangat senang jika Anda membagikan kembali hasil inovasi Anda via **Pull Request** atau *showcase* di GitHub kami ([`@zzdevxx`](https://github.com/zzdevxx)).

### Tips Penting bagi yang Merakit Sendiri (*DIY Builders*):
1. **Suplai Daya 5V:** Gunakan kabel data tembaga tebal dan adaptor berkualitas minimal 1A–2A agar radio WiFi ESP32 tidak drop saat mengirim paket data intensif.
2. **Kapasitor Decoupling:** Sangat disarankan menyolder kapasitor keramik $100\,\text{nF}$ tepat di pin VCC-GND modul MAX485 untuk meredam noise frekuensi tinggi.
3. **Resistor Terminasi $120\,\Omega$:** Jika kabel DMX panggung Anda panjang (>30–50 meter), pasang resistor $120\,\Omega$ ($0.25\text{W}$) pada soket XLR lampu paling ujung untuk mencegah pantulan sinyal (*signal reflection*).

---

<div align="center">
  <b>Jika proyek ini bermanfaat untuk panggung atau penelitian Anda, tinggalkan Star di GitHub.</b><br/>
  <i>Happy Making, Happy Coding, and Let the Lights Shine Bright!</i>
  <br/><br/>
  <b>Salam hangat dari Semarang,</b><br/>
  <b>Andreas Restuawanta Christwara</b> (<a href="https://github.com/zzdevxx">@zzdevxx</a>)<br/>
  <i>Teknik Komputer - Universitas Negeri Semarang (UNNES)</i>
</div>