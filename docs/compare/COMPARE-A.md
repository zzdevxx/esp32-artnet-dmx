# COMPARE A | Engine v4 vs v5 | ZZLIGHT ESP32 Art-Net DMX

Perbandingan sisi engine antara `artnet_dmx_v4.txt` (arsip) dan `artnet_dmx_v5.txt` (source aktif): buffering DMX, parser Art-Net, pacing frame, discovery node, reconnect WiFi, dan permukaan server. Tampilan LCD dibahas di `COMPARE-B.md`; screenshot tampilan web ada di `COMPARE-C.md`.

- v4: `D:\ANDREAS\PERSONAL\esp32-artnet-dmx\firmware\artnet_dmx_v4.txt` | 23.560 byte | 680 baris | SHA-256 `283128639452DECE7FEDF94D5A694AFD2B7DAF02C4211E663C6B4CC5F3493612`
- v5: `D:\ANDREAS\PERSONAL\esp32-artnet-dmx\firmware\artnet_dmx_v5.txt` label revisi 5.3 | 41.303 byte | 1.045 baris | SHA-256 `4F04F4C0BDF738EF052C2692915F685E176FB6D8BE0CCFF0292B51A17DF98AD3` (pasca-audit keamanan 8 Des 2026)
- Ukuran compile diukur 8 Des 2026 dengan arduino-cli dan core ESP32 4.0.0, board `esp32doit-devkit-v1`, library `LiquidCrystal_I2C` 2.0.0 dari sketchbook. Semua klaim waktu layar di dokumen ini turunan konstanta `delay()`/timer di source, bukan pengukuran osiloskop.

**Amendemen pasca-audit 8 Des 2026:** dokumen ini sudah diperbarui ke source v5 pasca-audit (hash pada metadata di atas; laporan audit 8 Des 2026 semula terpisah di `TEST.md` root workspace, dihapus pemilik pada 10 Des 2026, dan checklist verifikasi fisiknya dipindahkan ke Lampiran 2 dokumen ini). Cabang reconnect kini tetap berjalan pada state layar disconnect sehingga jalur fallback AP dan auto-heal tercapai lagi; `S_DEV_CONN` dan `S_MOD_CONN2` dihapus; `S_WIFI_ERR` kini tampil pada boot tanpa kredensial. Bagian yang masih berlabel historis menandai perilaku source sebelum perbaikan audit secara eksplisit. Nomor baris source v5 pada dokumen ini diselaraskan ke berkas v5.3 saat ini (1.045 baris): `DMXCoreTask` baris 373-422 (konstanta periode baris 370), `loop` baris 465-612, `sendArtPollReply` baris 615-694, `registerWebRoutes` baris 783-948, `setScreenState` baris 951-1015, `handleLCDAnimation` baris 1017-1045. Hardening 5.3 menambah baris sebelum fungsi-fungsi akhir, sehingga anchor pra-5.3 bergeser hingga puluhan baris. Revisi 5.3 pada hari yang sama menambahkan hardening keamanan non-LCD (Origin guard endpoint mutasi, penghapusan CORS wildcard, throttle dan tujuan port sumber ArtPollReply, pemeriksaan tulis NVS, VersInfo 5.3) tanpa mengubah isi simulasi LCD pada dokumen ini (hanya menggeser nomor baris fungsi sesudah titik sisip); rinciannya di subbab Revisi 5.3 pada `firmware/CHANGELOG.md`. Pada 10 Des 2026 dokumen induk dipecah menjadi tiga berkas: COMPARE-A.md (file ini, engine), COMPARE-B.md (LCD), dan COMPARE-C.md (web); inventaris frame B4A.11 ada di COMPARE-B.md, preview web ada di COMPARE-C.md, dan Lampiran 2 checklist H01-H10 tetap di COMPARE-A.md.

## Vonis singkat

v5 adalah lompatan satu generasi dari v4, bukan tambalan. Hampir semua subsistem berubah: buffering DMX, parser Art-Net, pacing frame, discovery node, pemulihan WiFi, dan pengendali LCD ditulis ulang. Biaya footprint-nya kecil: program hanya naik 7.340 byte (0,68% pada revisi 5.3) dibanding v4 pada core yang sama. Keuntungan terbesar yang terlihat langsung di panggung adalah laju frame DMX kurang-lebih dua kali lipat, frame bebas robekan (tearing) secara arsitektur, node terdeteksi otomatis oleh QLC+/grandMA3/Resolume, dan tidak ada lagi penguncian permanen di mode AP. Satu pengecualian serius pada jalur LCD/state WiFi v5 ditemukan audit 8 Des 2026: skenario WiFi hilang saat RUN dapat macet permanen di layar "WiFi Disconnect!" karena state layar ikut menggantikan mode jaringan. Temuan itu sudah diperbaiki di source yang dibandingkan dokumen versi terbaru ini; verifikasi fisiknya masih drill cabut-router H02 pada Lampiran 2 dokumen ini yang belum dijalankan agent, jadi perbaikan itu belum terbukti di hardware (COMPARE-B.md bagian B5 memperbarui statusnya).

## Angka kunci terukur

| Ukuran | v4 | v5 | Selisih |
|---|---:|---:|---:|
| Source | 23.560 byte, 680 baris | 41.303 byte, 1.045 baris | +17.743 byte (+75%), +365 baris (+54%) |
| Diff source v4 ke v5 | 739 insertions, 374 deletions |  |  |
| Program hasil compile (core 4.0.0) | 1.083.221 byte (82%) | 1.090.561 byte (83%) | +7.340 byte (+0,68%) |
| Variabel global | 55.448 byte (16%) | 55.992 byte (17%) | +544 byte |
| Buffer DMX di RAM | 2 x 512 byte | 3 x 512 byte | +512 byte |
| Task DMX (Core 0) | stack 2048, prioritas 2 | stack 4096, prioritas 10 |  |


## Bagian A: Apa yang diupdate dan diupgrade (non-LCD)

### A1. Buffer DMX: double menjadi triple

- v4: dua buffer 512 byte (`bufferA`/`bufferB`) dengan pointer `writeBuffer`/`readBuffer`. Loop jaringan menyalin payload sampai 512 byte **di dalam** spinlock (`portENTER_CRITICAL` menahan Core 1 lalu `memset` dan salin, `artnet_dmx_v4.txt:356-362`), lalu task DMX menukar pointer di spinlock lain.
- v5: pool tiga buffer `dmx_buf_pool[3][512]` dengan tiga peran pemilik jelas. Core 1 menyalin payload ke `dmx_rx_buffer` miliknya sendiri tanpa lock; spinlock hanya dipakai sesaat untuk menukar pointer ready dengan receive (`artnet_dmx_v5.txt:538-550`). Buffer yang sedang ditransmisikan Core 0 tak pernah disentuh penulis jaringan.

Dampak: jendela critical section menyusut dari salinan 512 byte menjadi pertukaran tiga pointer. Robekan frame (campuran dua frame dalam satu pengiriman DMX) tertutup secara arsitektur, bukan sekadar diperkecil peluangnya. Ini salah satu penyebab penilaian pemilik bahwa v5 terasa lebih responsif dan bersih dibanding v4 saat uji QLC+ 8 Des 2026.

### A2. Parser Art-Net: longgar menjadi ketat

| Aspek | v4 (`loop()`, baris 343-366) | v5 (`loop()`, baris 474-556) |
|---|---|---|
| Pemeriksaan identitas | `strncmp(packetBuffer, "Art-Net\0", 8)` pada buffer `char[530]` | `memcmp` 8 byte pada `uint8_t[576]` |
| OpCode | Hanya byte 9 (`0x50` untuk ArtDmx); opcode ArtPoll tidak dikenali lempar begitu saja | OpCode little-endian 16-bit utuh; ArtPoll (0x2000) dan ArtDmx (0x5000) dibedakan eksplisit |
| Filter universe | Byte 14 dibandingkan dengan `myUniverse` (0) saja: Sub-Net dan Net tidak diperiksa | Port-Address 15-bit penuh ((Net & 0x7F) digabung SubUni) harus tepat `0x0000` |
| Versi protokol | Tidak diperiksa | ProtVer wajib minimal 14, paket lebih lama dibuang |
| Panjang data | Lebih dari 512 dipotong diam-diam menjadi 512 (`if length > 512 length = 512`) | Helper `validateArtDmxLength()`: genap, 2-512, dan tidak melebihi payload yang benar-benar diterima; di luar itu paket dibuang |
| Datagram raksasa | `Udp.read(..., 530)` menyisakan sisa datagram di soket untuk terbaca sebagai awal paket berikutnya | Sisa datagram di-drain sampai habis lalu datagram terpotong dibuang utuh; paket berikut selalu mulai dari batas bersih |
| Antrean soket | Satu `parsePacket()` per putaran loop | Loop `while parsePacket()` menguras antrean setiap iterasi, dibatasi budget 64 paket per putaran sejak audit 8 Des 2026 agar banjir paket tidak melaparkan web/LCD |
| Telemetri | Tidak ada penghitung paket | `artnet_rx_count` bertambah di dalam spinlock hanya untuk paket valid, diekspos ke `/status` |

Dampak: pada jaringan panggung nyata yang berisi broadcast node lain, ArtPollReply, dan paket iseng, v5 hanya menerima frame Universe 0 yang sah dan tidak pernah mengotori frame berikutnya dengan sisa datagram. v4 dapat menerima potongan frame yang salah panjang dan salah sumber. Di jaringan bersih keduanya terlihat sama; bedanya muncul persis saat trafik padat, yaitu kondisi live show.

### A3. Discovery node: manual menjadi otomatis

v4 tidak menjawab ArtPoll sama sekali, sehingga operator wajib mengetik IP modul secara manual di QLC+/grandMA3/Resolume. v5 membalas ArtPoll dengan ArtPollReply 239 byte sesuai Art-Net 4 (`sendArtPollReply`, baris 615-694), termasuk nama node, MAC, dan Port-Address, sehingga software lighting menemukan modul otomatis. Dampak operasional: hilang satu langkah rawan salah ketik IP saat setup panggung. Pada revisi 5.3 balasan diarahkan ke port sumber peminta (sebelumnya selalu port 6454) dan dibatasi minimal 100 ms antar-balasan.

### A4. Pacing frame DMX: delay tetap menjadi periode tetap

- v4 (`DMXCoreTask`, baris 269-298): kirim break + 513 byte pada 250.000 baud 8N2 (10 bit per byte, sekitar 20,5 ms), lalu `vTaskDelay(22)` ms tetap. Periode total sekitar 43 ms, atau kurang-lebih 23 Hz, dan periode ini ikut berubah bila waktu transmisi berubah.
- v5 (`DMXCoreTask`, baris 373-422; konstanta `DMX_PERIOD_US` baris 370): mencatat waktu awal frame, mengirim, lalu menunggu sisa menuju periode tetap `DMX_PERIOD_US = 23220` (43,07 Hz nominal), dengan minimal satu tick yield agar watchdog ter-feed.

Dampak: laju frame v5 kurang-lebih dua kali v4 dan periodenya stabil terhadap variasi waktu transmisi. Untuk fixture dengan smoothing internal, ini terasa sebagai gerakan lebih halus dan respons fader lebih dekat ke perubahan konsol. Angka 43,07 Hz adalah nominal konstanta, belum diukur dengan osiloskop pada kedua versi.

Perbedaan pendamping: pin enable RS485 pada v4 selalu HIGH sejak task jalan (baris 271), sedangkan v5 menahan transceiver pada High-Z (`digitalWrite LOW`) sampai paket valid pertama diterima (gerbang `hasReceivedFirstPacket`, baris 378-382; pin diset LOW awal pada `setup()` baris 429). Sebelum konsol online, output v5 berhenti di bus, bukan terus-menerus mengirim frame nol.

### A5. WiFi: tidur modem, reconnect, dan jalan pulang dari AP

| Aspek | v4 | v5 |
|---|---|---|
| Modem sleep | Tidak diatur (default core berlaku, radio boleh tidur) | `WiFi.setSleep(false)` di semua jalur mode |
| Reconnect saat RUN | `WiFi.reconnect()` dipanggil **setiap putaran loop** selama putus (baris 380) | Dibatasi satu percobaan per 3 detik (`lastReconnectAttempt`, baris 571-574) |
| Gagal total 30 detik | `prefs.clear()` lalu `ESP.restart()`: kredensial **dihapus**, modul reboot ke nol | Transisi ke AP darurat tanpa menghapus kredensial (transisi baris 568-570), lalu percobaan latar belakang tiap 15 detik (baris 593-596) dan auto-heal ke RUN bila tersambung |
| Gagal login awal (password salah) | `S_WIFI_FAIL` lalu `startAP()` mode `WIFI_AP` saja; tidak ada percobaan STA latar belakang, modulun permanen di AP sampai reboot manual | `WIFI_AP_STA` bila kredensial tersimpan; loop terus mencoba `WiFi.begin` tiap 15 detik dan berpindah sendiri ke RUN bila router kembali atau password dibetulkan |
| mDNS dan UDP | `MDNS.begin`/`Udp.begin` dipanggil tanpa `end`/`stop` pendahulu pada pergantian mode | `startAP()` menjalankan `dnsServer.stop()` sebelum captive portal mulai dan `Udp.stop()` sebelum `Udp.begin` ulang; jalur masuk STA (`connectWiFi` dan auto-heal dari AP) menjalankan `dnsServer.stop()`, `MDNS.end()` lalu `MDNS.begin("zzlight")`, dan `Udp.stop()` sebelum `begin` ulang |
| Handle NVS | `prefs.begin` sekali di setup dan tidak pernah ditutup selama runtime | `prefs.end()` sesudah baca awal dan sesudah tiap tulis di handler web |

Dampak: v5 menghilangkan dua jebakan operasional v4, yaitu radio yang agresif di-spam reconnect dan penghapusan kredensial saat router mati 30 detik (operator harus mengetik ulang SSID/password di tengah show). Konsekuensi LCD dari baris ini dibahas di COMPARE-B.md; satu jalur v5 (WiFi hilang saat RUN) dahulu macet secara state machine dan menjadi temuan koreksi utama; jalur itu sudah diperbaiki pada audit 8 Des 2026 dan menunggu verifikasi fisik H02 (COMPARE-B.md bagian B5-1).

### A6. Web server: rute ganda menjadi satu, dan permukaan HTTP diperkeras

- v4 mendaftarkan rute dua kali lewat `setupAPServer()` dan `setupRunServer()` (14 registrasi `server.on(...)` untuk 10 jalur unik menurut hitungan source). Halaman utama, status, reset, dan reboot terdaftar di dua fungsi mode; pergantian mode berisiko route shadowing.
- v5 mendaftarkan seluruh rute tepat satu kali di `registerWebRoutes()` (baris 783-948) dan handler memeriksa `currentState` secara eksplisit.

Perbedaan perilaku terkait:

| Endpoint / aspek | v4 | v5 |
|---|---|---|
| `/` | Halaman berbeda per fungsi pendaftaran mode | Satu handler state-aware; AP menyajikan halaman setup, RUN menyajikan monitor |
| `/scan` | Hanya ada di mode AP | Terdaftar selalu, tetapi saat RUN membalas 403 agar pemindaian tidak memicu channel hopping di tengah show |
| `/reset` | Langsung menghapus kredensial dan restart kapan pun | Membalas 409 bila DMX aktif mengalir kurang dari 3 detik (proteksi live show), selain itu jalan seperti v4 |
| `/status` | IP, SSID, status teks, RSSI, status DMX kasar | IP, SSID dengan JSON escaping, mode AP/RUN, jumlah stasiun, RSSI, status DMX, dan penghitung paket valid; status AP menjadi `No Device` bila nol stasiun (revisi 5.3) |
| JSON SSID | Konkatenasi string mentah; SSID berisi kutip/pemisah dapat merusak JSON | SSID pada `/status` dan `/scan` keluar lewat `escapeJsonString()`; field lain pada JSON status adalah konstanta internal/IP numerik |
| SSID hasil scan ke DOM | Disisipkan sebagai HTML | Dimasukkan lewat `textContent` |
| Validasi panjang form | Tidak ada; nilai apa pun ditulis ke NVS | SSID 1-32 dan password maksimal 63 divalidasi, di luar itu 400 |
| Akses kembali setup dari monitor | Hanya dari halaman RUN buatan v4 yang memuat tautan tersembunyi hingga status tertentu | Tautan setup selalu tersedia di monitor |
| Jam monitor | Waktu browser klien (sama di kedua versi) | Waktu browser klien (sama) |
| Kontrak visual tombol | Warna dasar per kelas tombol | Lima status eksplisit (default/hover/focus-visible/active/disabled) dan angka tabular-nums |

Dampak: v5 lebih aman terhadap SSID jahat atau aneh, tidak menguras NVS dengan input sampah, dan prilaku rute tidak berubah diam-diam saat modul berganti mode berkali-kali. Untuk operator, beda yang paling terasa adalah `/scan` yang menolak saat show berjalan dan `/reset` yang menolak saat DMX aktif, dua-duanya pengaman yang tidak ada di v4 (di v4, memindai dari RUN memang tidak tersedia karena rutenya tidak terdaftar).

### A7. Biaya semua upgrade itu

Perbaikan A1 sampai A6 (sebelum hardening keamanan 5.3) hanya menambah 6.244 byte program (+0,58%) dan 536 byte RAM global pada core 4.0.0. Total revisi 5.3 terhadap v4 adalah +7.340 byte program (+0,68%) dan +544 byte RAM (tabel Angka kunci), karena hardening 5.3 menambah 1.096 byte program. Dengan kata lain, harga hardening v5 di memori nyaris nol; perbedaan utamanya adalah kompleksitas state machine, yang efek sampingnya muncul di LCD (COMPARE-B.md).

## Dampak keseluruhan per situasi pakai

| Situasi | v4 | v5 | Unggul |
|---|---|---|---|
| Show live stabil, jaringan bersih | Jalan, frame kurang-lebih 23 Hz, rawan tearing secara teori | Frame 43,07 Hz nominal, triple buffer, drain antrean | v5 jelas |
| Jaringan kotor (broadcast node lain, ArtPoll, paket malformed) | Universe hanya dicek satu byte; panjang salah dipotong; sisa datagram mengotori paket berikut | Filter 15-bit + ProtVer + validasi panjang + drain utuh | v5 jelas |
| Setup awal oleh operator baru | Layar boot 9 detik dengan teks penjelas walau menyesatkan; portal captive sama | BOOT 1 detik + `WiFi Not Set!` 2 detik lalu AP (sekitar 3 detik); layar penjelasan akurat | v5: sama komunikatifnya untuk jalur ini dan tetap jauh lebih cepat dari urutan 9 detik v4 |
| Salah password saat boot | AP muncul, kredensial tetap, tidak ada auto-retry | AP_STA + retry 15 detik + auto-heal ke RUN | v5 jelas |
| Router mati 30 detik di tengah show | Kredensial dihapus, restart, operator mengetik ulang dari nol | Fallback AP tanpa hapus kredensial lalu auto-heal (diperbaiki pada audit 8 Des 2026; verifikasi fisik H02 pending) | v5 sesudah perbaikan, dengan syarat H02 lolos; sebelum perbaikan v4 yang benar-benar pulih dengan biaya hilang kredensial |
| HP bergabung ke AP berulang kali | Loop beku 3 detik tiap bergabung | Baris status berganti tanpa jeda | v5 |
| LCD/kabel I2C lepas | Tanpa timeout eksplisit di source | Timeout 25 ms eksplisit | v5 |
| Konsol pada jaringan yang sama | Wajib IP manual | ArtPollReply auto-discovery | v5 |

## Penutup

Delta v4 ke v5 bernilai besar untuk perilaku jaringan dan output DMX dengan biaya memori nyaris nol. Di sisi LCD, v5 mengadopsi model non-blocking yang benar (tidak ada lagi delay 3 detik di tengah loop, tidak ada lagi layar beku 6 detik saat pulih, boot jauh lebih cepat). Audit 8 Des 2026 menemukan dan memperbaiki satu regresi state machine pada skenario WiFi hilang saat RUN serta membersihkan state mati; perbaikan itu menunggu verifikasi fisik H02 sesudah flash ulang pemilik. Kesimpulan: pakai v5 pasca-audit sebagai basis, dan selesaikan drill H01 sampai H03 pada Lampiran 2 dokumen ini sebelum uji lapangan FASE 6. Rincian tampilan LCD ada di `COMPARE-B.md` dan preview web di `COMPARE-C.md`.

## Lampiran: cara angka diperoleh

- Compile: `arduino-cli compile --fqbn esp32:esp32:esp32doit-devkit-v1` pada salinan staging bernama cocok di TEMP (BuildOnly, board tidak disentuh), core 4.0.0, 8 Des 2026. Hasil v4 1.083.221 byte (82%), global 55.448 byte (16%); v5 revisi 5.3 1.090.561 byte (83%), global 55.992 byte (17%).
- Diff source: `git diff --no-index --stat` antara kedua berkas menghasilkan 739 insertions dan 374 deletions (keadaan pasca-audit keamanan revisi 5.3).
- Angka laju frame v4 (kurang-lebih 23 Hz) adalah penjumlahan waktu transmisi 513 byte pada 250.000 baud 8N2 (sekitar 20,5 ms) dan delay task 22 ms dari source; belum diukur dengan instrumen.
- Seluruh durasi layar adalah penjumlahan konstanta `delay()` dan hold di source. Perilaku yang diprediksi dari alur kontrol (khususnya temuan B5-1) ditandai sebagai turunan source dan memerlukan uji cabut-router untuk verifikasi fisik.


## Lampiran 2: Checklist verifikasi fisik H01-H10 (pindahan dari TEST.md)

Tabel berikut dipindahkan dari `TEST.md` laporan audit 8 Des 2026. Berkas `TEST.md` dihapus pemilik pada 10 Des 2026, dan seluruh rujukan verifikasi fisik H01-H10 pada dokumen ini sekarang menunjuk ke lampiran ini. Flash ulang memakai method clean pemilik (sketch kosong dulu, lalu source ini, tahan BOOT saat Upload). Salinan sketchbook terverifikasi pada 10 Des 2026 berhash sama dengan source pada metadata dokumen ini. Status semua item: belum dijalankan agent; wajib dijalankan pemilik sesudah flash ulang.

| ID | Skenario fisik | Keadaan yang diharapkan |
|---|---|---|
| H01 | Flash source pasca-audit, boot, QLC+ Universe 0 menyalakan PAR | Layar boot lalu Connecting lalu RUN + IP; PAR mengikuti fader |
| H02 | Cabut router saat RUN selama 60 detik, lalu sambungkan lagi | Layar `WiFi Disconnect!`/`Reconnecting...`; sesudah 30 detik `Fallback to AP..` 2 detik lalu beranda AP; router kembali lalu auto-heal ke RUN tanpa menyentuh modul. Kegagalan pada langkah ini berarti perbaikan T14 belum terverifikasi fisik |
| H03 | Cabut router 5 detik saat RUN | Layar disconnect sebentar, lalu langsung RUN saat router kembali |
| H04 | Boot dengan password salah, lalu betulkan dari portal | Failed 2,5 detik, AP muncul, simpan kredensial baru, restart, lalu RUN |
| H05 | Boot pertama tanpa kredensial (sesudah reset) | BOOT, `WiFi Not Set!`/`Switching AP...` 2 detik, lalu AP `192.168.4.1` |
| H06 | HP bergabung dan terputus dari AP | Baris kedua LCD AP (baris 1 pada kode) berganti `Device Connect!` lalu kembali ke IP, tanpa pembekuan |
| H07 | ArtPoll discovery dari QLC+ | Node ZZLIGHT muncul otomatis pada dialog Art-Net QLC+ (bukan hanya IP manual) |
| H08 | Reset dari web saat DMX aktif, lalu saat idle | Aktif: HTTP 409 dan modul tetap jalan. Idle: layar reset tampil sekitar 1,5 detik lalu restart ke AP |
| H09 | Soak 1 jam dengan streaming | `/status` `rx_count` terus naik, tidak ada restart spontan, modul hangat wajar dan tidak panas berlebih; catu 5V stabil |
| H10 | Opsional bench: lepas kabel LCD saat RUN | Output DMX tetap jalan; LCD dapat membeku/garbled; sambung kembali kabel, layar pulih pada transisi state berikutnya |
