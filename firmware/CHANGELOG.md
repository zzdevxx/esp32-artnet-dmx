# CHANGELOG.md | firmware/

Catatan perubahan lengkap source firmware Art-Net ke DMX512 di folder ini, dari versi v1 sampai v5. Berkas ini ditulis untuk dua pembaca: pemilik proyek yang memelihara riwayatnya, dan pembangun prototipe publik yang ingin membuat modul yang sama atau memilih versi yang tepat untuk dipakai.

Catatan rilis level repo tetap ada di `../CHANGELOG.md`. Berkas ini fokus pada satu hal: apa yang berubah di dalam source dari satu revisi ke revisi berikutnya, supaya pembaca publik bisa memahami alasan setiap perubahan dan akibatnya saat upgrade atau downgrade.

## Cara membaca versi

1. **ID versi adalah nomor berkas.** Berkas `artnet_dmx_v1.txt` adalah versi v1, berkas `artnet_dmx_v5.txt` adalah versi v5. Setiap berkas diawali banner komentar berisi ID versinya.
2. **Folder ini txt-only.** Tidak ada sketch `.ino` di repo. Untuk memakai versi mana pun, isinya disalin menjadi sketch Arduino IDE: buka txt di editor teks, salin semua, tempel semua ke sketch baru di Arduino IDE, lalu upload dari IDE. Script `../tools/sync_to_arduino_ide.ps1` melakukan penyalinan yang sama dari source aktif ke sketchbook.
3. **v5 adalah versi yang direkomendasikan untuk dipakai.** v1 sampai v4 dipertahankan sebagai arsip pembelajaran dan pembanding. Semua perbaikan keamanan, validasi paket, dan hardening event ada di v5.
4. **Ukuran dan hash pada tabel adalah keadaan sesudah banner versi dan renumbering 8 Desember 2026.** Banner hanya komentar di kepala berkas. SHA-256 lengkap selalu dicatat di `SYNC.md` folder ini.

## Catatan renumbering 8 Desember 2026

Pada 8 Desember 2026 penomoran versi dirampingkan. Berkas v5 lama (hardening November 2026, 38.941 byte) **dihapus** karena dua cacat: bug payload terpotong pada penerimaan ArtDmx (lihat bagian v5 di bawah), dan kegagalan flash saat uji sehingga LCD tidak menampilkan apa pun. Berkas v6 lama kemudian **direname menjadi v5** dan menjadi satu-satunya source aktif. Isi v5 baru identik dengan v6 lama kecuali banner nomor versinya; tidak ada perubahan logika.

Akibatnya, penyebutan "v5" dan "v6" pada baris jejak git sebelum 8 Desember 2026 merujuk berkas lama. Berkas v5 lama dan nama berkas v6 lama masih terbaca di riwayat git sebelum commit renumbering. Pembaca yang membandingkan hash lama di dokumen sebelum tanggal ini dengan keadaan sekarang akan melihat perbedaan itu.

## Matriks kompatibilitas antar versi

Wiring hardware tidak berubah antar versi. Semua versi memakai pin yang sama: DMX TX pada GPIO17, DMX RX pada GPIO16, enable transceiver RS485 pada GPIO4, LCD I2C pada SDA GPIO21 dan SCL GPIO22, alamat LCD 0x27. Pembangun yang sudah merakit versi lama bisa langsung memakai v5 tanpa mengubah kabel.

| Versi | Baris kode | Library eksternal yang wajib diinstall | Core ESP32 yang tercatat di source | Peran |
|---|---:|---|:---|:---|
| v1 | 164 | `WiFiManager`, `ArtnetWifi`, `LiquidCrystal_I2C` | Tidak tercatat di source | PoC awal |
| v2 | 589 | `LiquidCrystal_I2C` | Board ESP32 v3.3.8 pada header source | Dual-core dan WebServer mandiri |
| v3 | 682 | `LiquidCrystal_I2C` | Board ESP32 v3.3.8 pada header source | Double buffer dan filter universe |
| v4 | 680 | `LiquidCrystal_I2C` | Board ESP32 v3.3.8 pada header source | Captive portal |
| v5 (label revisi 5.3) | 1.045 | `LiquidCrystal_I2C` 2.0.0 direkomendasikan | Core v3.x pada header source; terverifikasi compile pada 3.3.12 dan 4.0.0 | Source aktif: hardening produksi, korektif, dan audit keamanan |

Catatan matriks:

1. Library `LiquidCrystal_I2C` adalah satu-satunya library eksternal sejak v2. Semua library lain yang dipakai (`WiFi`, `WebServer`, `DNSServer`, `Preferences`, `WiFiUdp`, `ESPmDNS`, `Wire`, `esp_timer`) adalah bawaan core ESP32.
2. Untuk core ESP32 3.x, pasang `LiquidCrystal_I2C` versi 2.0.0 yang metadata arsitekturnya `all`. Versi lama 1.1.2 dengan nama ber-spasi metadata-nya khusus AVR dan di Arduino IDE akan ditandai tidak kompatibel dengan board ESP32, meskipun kodenya masih bisa dikompilasi dengan peringatan.
3. Kredensial WiFi memakai namespace NVS `wifi_data` dengan kunci `ssid` dan `pass` yang sama persis dari v2 sampai v5. Upgrade dari v2, v3, atau v4 langsung ke v5 mempertahankan kredensial yang sudah tersimpan. Perangkat yang masih menjalankan v5 lama (berkasnya sudah dihapus) juga mempertahankan kredensial saat diganti ke v5 baru karena namespace yang sama. Upgrade dari v1 tidak mempertahankan kredensial karena v1 menyimpan lewat `WiFiManager` dengan skema penyimpanan internalnya sendiri, jadi modul akan boot ke mode AP untuk disetel ulang satu kali.

## v1: Proof of Concept

Commit pertama pada riwayat git folder ini adalah import awal `1eb1ac9` tanggal 20 Agustus 2026. v1 sampai v4 masuk bersamaan pada commit itu sebagai satu paket tutorial, firmware, skematik, foto, dan laporan. Teks v1 di folder ini adalah snapshot tahap PoC dari paket tersebut.

### Ditambahkan

1. Penerima Art-Net berbasis pustaka `ArtnetWifi` dengan callback frame DMX per universe. Datagram UDP port 6454 diterima pustaka, dan callback menulis data ke buffer DMX lokal.
2. Portal konfigurasi WiFi berbasis `WiFiManager`. Pengguna menyambungkan HP ke AP bawaan pustaka itu dan mengisi kredensial lewat halamannya.
3. Pengiriman DMX lewat `HardwareSerial` nomor 2 pada TX GPIO17 dan RX GPIO16. Pin enable transceiver adalah GPIO4 dengan nama `DE_RE_PIN`, dipasang statis pada posisi transmit saat `setup()`.
4. Tampilan LCD 16x2 I2C dengan helper animasi ketik dan tampil layar sederhana.
5. Pembuatan break DMX lewat penulisan level pin TX secara langsung pada fungsi pengirim manual.

### Keterbatasan pada versi ini

1. Bergantung pada dua pustaka eksternal khusus (`WiFiManager` dan `ArtnetWifi`) di luar library LCD. Perilaku portal dan parser Art-Net sepenuhnya mengikuti pustaka tersebut.
2. Arsitektur satu alur: penerimaan jaringan dan pengiriman DMX berjalan pada alur yang sama, jadi beban jaringan langsung memengaruhi keteraturan frame.
3. Tidak ada registrasi rute WebServer sendiri, tidak ada captive portal DNS mandiri, tidak ada discovery ArtPoll, dan tidak ada filter Port-Address yang eksplisit di source.
4. Tidak ada pemisahan kepemilikan buffer antar core karena belum ada pembagian core.
5. Tidak ada fail-safe blackout yang terdokumentasi di source, tidak ada timeout bus I2C eksplisit, dan modem sleep WiFi tidak diatur.

### Catatan upgrade ke v2

Upgrade v1 ke v2 adalah perubahan platform terbesar dalam riwayat folder ini, bukan tambalan kecil. Pustaka `WiFiManager` dan `ArtnetWifi` dihapus, parser Art-Net ditulis sendiri di atas `WiFiUdp`, portal ditulis sendiri di atas `WebServer`, dan penyimpanan berganti ke `Preferences`. Pembangun yang memakai v1 harus memasang ulang setelan WiFi setelah upgrade.

## v2: Dual-core, WebServer mandiri, dan NVS

### Ditambahkan

1. Pemisahan dua core FreeRTOS: task pengirim DMX diikat ke Core 0 lewat `xTaskCreatePinnedToCore`, sedangkan penerimaan UDP, WebServer, dan LCD tetap di Core 1 lewat `loop()`.
2. WebServer konfigurasi sendiri dengan registrasi rute untuk halaman utama, scan jaringan, simpan kredensial, status, reset, dan reboot. Pada source v2 rute-rute ini didaftarkan di dua tempat sesuai mode, sehingga jalur halaman utama tercatat dua kali.
3. Penyimpanan kredensial WiFi ke `Preferences` namespace `wifi_data`, menggantikan penyimpanan internal `WiFiManager`.
4. mDNS agar modul bisa dipanggil sebagai `zzlight.local`.
5. Percobaan autentikasi WPA2-Enterprise kampus lewat `WiFi.begin` dengan metode PEAP, didukung pencatatan waktu lewat `time.h` dan pengambilan waktu jaringan untuk halaman monitor.
6. State machine LCD dengan nama state boot, connecting, WiFi error, AP mode, device connected, module connected, run, WiFi reset, WiFi disconnect, dan WiFi fail.
7. Pelacakan waktu paket Art-Net terakhir untuk keperluan status dan fail-safe.
8. Pin enable transceiver distandardisasi menjadi `DMX_EN_PIN` pada GPIO4 dan dikendalikan dari task DMX: aktif hanya sesudah paket valid pertama diterima.

### Diubah

1. Parser Art-Net berpindah dari callback pustaka `ArtnetWifi` ke pembacaan soket UDP manual di `loop()`.
2. Portal konfigurasi berpindah dari halaman `WiFiManager` ke halaman HTML sendiri yang dilayani `WebServer`.
3. Format simpan kredensial menjadi pasangan kunci `ssid` dan `pass` pada namespace `wifi_data`.

### Keterbatasan pada versi ini

1. Buffer DMX masih buffer tunggal yang dibagi antar core, sehingga penulis jaringan berpotensi menimpa buffer yang sedang ditransmisikan task DMX (frame tearing). Ini diperbaiki bertahap pada v3 dan diselesaikan arsitekturnya pada v5.
2. Belum ada captive portal DNS, jadi pengguna harus menavigasi alamat AP secara manual untuk membuka portal.
3. Belum ada discovery ArtPoll, jadi pengendali harus diarahkan ke IP modul secara manual.
4. Modem sleep WiFi belum dinonaktifkan secara eksplisit, sehingga latensi jaringan bisa bervariasi mengikuti kebijakan tidur radio.
5. Percobaan WPA2-Enterprise menambah kompleksitas yang kemudian tidak diteruskan; fitur itu dihapus pada v4.

### Catatan upgrade ke v3

Tidak ada perubahan wiring atau library. Alasan utama upgrade adalah perbaikan keamanan buffer dan filter paket pada v3.

## v3: Double buffering dan filter universe

### Ditambahkan

1. Double buffering ping-pong dengan dua pointer `writeBuffer` dan `readBuffer`. Penukaran pointer dilindungi spinlock `portMUX_TYPE` agar Core 1 tidak menulis buffer yang dibaca Core 0.
2. Filter Sub-Net dan Universe pada header ArtDmx sebelum payload diterima. Paket untuk universe lain dibuang di gerbang.
3. State LCD diperluas: state module connected dan WiFi disconnect masing-masing dipecah menjadi dua tahap agar teks status yang tampil selama transisi tidak saling menimpa.
4. Penajaman durasi break dan mark-after-break pada pengiriman DMX memakai jeda serial sebelum byte data, yang presisinya menjadi dasar teknik yang sama pada v4 dan v5.

### Diubah

1. Kepemilikan buffer berubah dari satu buffer bersama menjadi dua buffer dengan pemilik peran yang jelas melalui penukaran pointer.
2. Keputusan penerimaan paket berubah dari menerima semua frame menjadi menerima hanya frame pada Sub-Net dan Universe yang cocok.

### Keterbatasan pada versi ini

1. Belum ada captive portal DNS hijack. Halaman portal tetap harus dibuka dengan mengetikkan alamat AP.
2. Belum ada ArtPollReply, jadi QLC+, grandMA, dan Resolume tidak dapat menemukan modul secara otomatis.
3. Pacing frame masih berbasis penundaan tugas, belum memakai penyerapan waktu transmisi berbasis `esp_timer` seperti v5.
4. Pendaftaran rute WebServer masih berada di dua tempat sesuai mode, sama seperti v2.
5. Modem sleep WiFi dan timeout I2C eksplisit belum diatur.

### Catatan upgrade ke v4

Tidak ada perubahan wiring atau library. Upgrade membawa captive portal dan penyederhanaan jam monitor.

## v4: Captive portal dan jam sisi klien

### Ditambahkan

1. Captive portal lengkap memakai `DNSServer` dengan hijack wildcard ke alamat AP. Rute probe `/generate_204` untuk Android dan `/hotspot-detect.html` untuk iOS membuat pop-up login sistem operasi membuka halaman setup secara otomatis.
2. Pemisahan halaman setup dan halaman monitor menjadi rute `/setup` dan `/monitor` yang eksplisit, di samping halaman utama `/`.
3. Jam pada halaman monitor dihitung di sisi klien dari waktu browser, menggantikan pengambilan waktu jaringan. Library `time.h` dan jalur NTP dihapus.
4. Tipografi Web UI diperluas, termasuk halaman konfirmasi penyimpanan kredensial tersendiri.

### Diubah

1. Alur operator berubah dari mengetik alamat AP secara manual menjadi mengikuti pop-up captive portal sistem operasi, lalu memilih jaringan dari daftar scan atau mengetiknya manual.
2. Sumber waktu halaman monitor berubah dari waktu jaringan modul menjadi waktu peramban pengguna.
3. Fail-safe blackout 10 detik sesudah paket valid terakhir menjadi perilaku terdokumentasi yang eksplisit pada baris ini.

### Dihapus

1. Percobaan WPA2-Enterprise pada kode jaringan.
2. Ketergantungan waktu jaringan untuk jam monitor.

### Keterbatasan pada versi ini

1. Rute WebServer masih didaftarkan di dua tempat sesuai mode. Hitungan registrasi pada source v4 adalah 14 kali `server.on(...)` untuk 10 jalur unik, karena halaman utama, status, reset, dan reboot terdaftar pada fungsi mode AP dan fungsi mode monitor. Pola ini rawan route shadowing saat mode berganti dan diperbaiki total pada v5.
2. Belum ada ArtPollReply, jadi discovery otomatis oleh software lighting belum tersedia; operator tetap mengarahkan IP secara manual.
3. Pacing frame masih berbasis penundaan tugas. Periode dan penghitung paket dengan `esp_timer` masuk pada baris keturunan v5.
4. Belum ada triple buffering. Double buffer spinlock dari v3 dipertahankan.
5. Modem sleep WiFi belum dinonaktifkan secara eksplisit.

### Catatan konteks keturunan

Sesudah snapshot txt v4, baris sketch kerja pada masa yang sama berlanjut lewat commit `cddd36f` tanggal 19 Oktober 2026 yang menambahkan periodic pacing dan penghitung paket. Fitur itu hidup di baris sketch kerja dan menyatu ke dalam baris v5, bukan ke dalam berkas txt v4 di folder ini. Pembaca publik yang membandingkan txt v4 dengan commit Oktober 2026 tidak akan menemukan `esp_timer` di txt v4 karena memang snapshotnya mendahului perubahan tersebut.

## v5: Hardening produksi dan korektif (source aktif)

Berkas v5 saat ini adalah source aktif. Isinya menggabungkan dua tahap yang semula terpisah. Tahap pertama adalah hardening produksi yang masuk pada baris pengembangan v5 lama (commit `2fcf160`, `d53e8b9`, rangkaian commit UI 12 November 2026, dan `183c6ac` 22 November 2026): triple buffering, discovery ArtPoll, registrasi rute satu kali, pacing berbasis `esp_timer`, auto-heal AP, dan pengamanan web. Tahap kedua adalah koreksi validasi paket yang semula diterbitkan sebagai v6. Pada renumbering 8 Desember 2026, berkas v5 lama dihapus dan berkas v6 lama menjadi v5 ini, sehingga pembangun langsung mendapat keseluruhan isi satu berkas.

### Ditambahkan

1. **Triple buffering.** Tiga buffer 512 kanal dalam satu pool `dmx_buf_pool[3][512]` dengan tiga peran pemilik: buffer transmit milik Core 0, buffer ready, dan buffer receive milik Core 1. Penukaran hanya terjadi lewat spinlock singkat, sehingga penulis jaringan tidak pernah menyentuh buffer yang sedang keluar ke kabel DMX.
2. **Discovery ArtPoll dan ArtPollReply.** Modul menjawab broadcast ArtPoll dengan balasan 239 byte berisi alamat IP, port, nama node, jenis port output DMX512, alamat MAC, dan dukungan Port-Address 15-bit, sehingga QLC+, grandMA3, dan Resolume dapat menemukan modul otomatis.
3. **Filter Port-Address 15-bit penuh.** Penerimaan dibatasi tepat pada Net 0, Sub-Net 0, Universe 0 (Port-Address `0x0000`). Perbandingan memakai byte Net dengan bit tertinggi dibuang dan byte SubUni penuh.
4. **Periodic pacing berbasis `esp_timer`.** Setiap frame mencatat waktu awal, mengirim break dan 513 byte pada 250000 baud 8N2, lalu menunggu sisa periode. Konstanta periode adalah 23.220 microsecond, setara 43,07 Hz sebagai angka nominal desain. Durasi tempuh serial satu frame penuh mendekati 22,68 ms, sehingga sisa tunggu normal berada di bawah resolusi tick dan task tetap memberi jalan lewat penundaan satu tick.
5. **Penghitung paket valid atomik.** `artnet_rx_count` bertambah hanya untuk paket ArtDmx yang lolos validasi lengkap dan diekspos lewat API status.
6. **API status dinamis.** Endpoint `/status` melaporkan IP, SSID dengan escaping JSON, mode AP atau RUN, jumlah stasiun, RSSI pada mode RUN, penghitung paket, dan status DMX Active, No Signal, atau Loss Signal.
7. **Auto-heal dari mode AP.** Bila modul berada di AP darurat tetapi kredensial tersimpan ada, modul tetap membuka AP sambil mencoba menyambung ke router tersimpan di latar belakang. Bila berhasil, modul pindah ke mode STA penuh dan mDNS didaftarkan ulang.
8. **Timeout bus I2C.** `Wire.setTimeOut(25)` membatasi waktu tunggu bus agar LCD yang lepas tidak membekukan loop jaringan tanpa batas.
9. **Modem sleep WiFi dinonaktifkan** melalui `WiFi.setSleep(false)` pada semua jalur mode, untuk menghindari jeda bangun radio yang tidak beraturan.
10. **Pengamanan antarmuka web.** SSID hasil scan dimasukkan ke DOM lewat `textContent`, semua string JSON keluar melewati fungsi escaping, panjang SSID dan kata sandi divalidasi sebelum tulis NVS, dan header CORS ditambahkan pada endpoint telemetri.
11. **Kontrak visual tombol lima status** pada Web UI: default, hover, focus-visible, active, dan disabled. Angka telemetri memakai tabular-numerals agar layout monitor tidak bergeser saat nilai berubah.
12. **Test suite Playwright** pada `tools/test_web_playwright_chrome.py` yang mengekstrak template HTML dari source firmware, menjalankan server mock, dan memeriksa halaman setup serta monitor pada dua ukuran viewport.

### Diubah

1. **Registrasi rute satu kali.** Seluruh sepuluh rute unik didaftarkan tepat satu kali lewat `registerWebRoutes()` pada `setup()`, menggantikan pendaftaran ganda per mode pada v2 sampai v4. Penggantian ini menghapus risiko route shadowing saat modul berganti mode berkali-kali.
2. **Urutan boot LCD dibersihkan.** Layar boot hanya menampilkan nama proyek, tanpa kilatan pesan tersambung yang keliru dari inisialisasi awal.
3. **Notifikasi LCD diseragamkan.** Frasa `Device Connect!` dipakai konsisten untuk kejadian stasiun AP tersambung di seluruh state.
4. **Navigasi dua arah setup dan monitor.** Halaman monitor selalu menyediakan tautan kembali ke setup, termasuk saat modul sudah dalam mode RUN.
5. **Penundaan portabel.** Pola penundaan pada kernel transmisi disesuaikan agar watchdog task tetap ter-feed pada semua jalur tunggu.
6. **Repo menjadi txt-only.** Berkas sketch `.ino` dihapus dari `firmware/` dan dari cermin thesis. Source aktif adalah txt revisi terbaru, saat ini v5. Alasannya teknis dan terbukti di lapangan: Arduino IDE dan arduino-cli mensyaratkan nama berkas sketch sama dengan nama foldernya, sehingga membuka `.ino` dari folder firmware selalu memicu dialog pemindahan file atau galat sketch hilang. Metode resmi sekarang adalah menempel isi txt ke sketch baru di Arduino IDE, atau memakai script sinkron ke sketchbook.
7. **Flasher Windows ditulis ulang terhadap kegagalan nyata.** Flasher sekarang men-staging salinan txt yang diganti nama menjadi sketch di folder bernama sama, memvalidasi artefak hasil build, mewajibkan port COM eksplisit yang berstatus OK, dan membersihkan direktori staging sesudah selesai.
8. **Argumen esptool memakai sintaks v5.** Perintah dan opsi memakai tanda hubung (`write-flash`, `--flash-mode`, `--flash-freq`, `--flash-size`). Bentuk underscore peninggalan esptool v4 membuat esptool 5.3.1 keluar dengan kode 2 sebelum menyentuh board.
9. **Penomoran versi disederhanakan menjadi satu sistem**: nomor berkas txt adalah ID versinya. Label nomor software lama untuk source aktif dihapus dari source dan dokumen aktif. Prompt perancangan awal dipindah keluar dari folder firmware ke `zzluxora-thesis/notes/artnet_prompt.txt`, agar folder firmware hanya berisi source berversi ditambah changelog dan sync notes.

### Diperbaiki

1. Variabel animasi LCD dideklarasikan global sebelum dipakai state machine, menghapus bloker kompilasi yang sempat tertanam pada baris pengembangan hardening.
2. Hindcasting bug lama pada commit `183c6ac` ditutup lewat proteksi live-show: endpoint scan mengembalikan 403 selama mode RUN agar discovery radio tidak memicu channel hopping saat show berjalan, dan endpoint reset mengembalikan 409 bila paket DMX aktif mengalir kurang dari tiga detik.
3. Pencabutan mDNS dan pendaftaran ulang sesudah reconnect memastikan nama `zzlight.local` kembali terlihat oleh jaringan setelah pergantian mode.
4. **Validasi panjang ArtDmx menjadi satu helper terpusat** `validateArtDmxLength()`. Paket hanya diterima bila panjang berada pada rentang 2 sampai 512, berjumlah genap sesuai spec Art-Net 4, dan tidak melebihi payload yang benar-benar ada pada datagram yang diterima.
5. **Payload kini dihitung dari ukuran datagram asli** (`packetSize`), bukan dari banyak byte yang sempat disalin aplikasi. Datagram yang lebih besar dari buffer aplikasi ditandai terpotong, sisanya di-drain sampai habis, lalu seluruh datagram dibuang. Paket valid berikutnya selalu mulai dari batas datagram yang bersih. Inilah perbaikan atas bug utama v5 lama: panjang yang tersedia dihitung dari `bytesRead` ke buffer 576 byte sehingga sisa datagram tidak dibuang dan dapat terbaca sebagai awal paket berikutnya.
6. **Guard payload negatif** ditambahkan sebelum nilai payload diteruskan sebagai `size_t`, sehingga jalur validasi tidak bergantung pada urutan pemeriksaan sebelumnya.
7. **Komentar performa ditulis ulang secara faktual.** Klaim latensi dan jitter tanpa pengukuran pada revisi lama diganti pernyataan jujur: angka periode adalah nominal desain dan belum terukur di hardware pada revisi ini. Dua komentar durasi spinlock yang menulis klaim nanodetik juga diluruskan menjadi penyebutan spinlock biasa.
8. **State machine WiFi hilang diperbaiki (audit 8 Des 2026).** Cabang reconnect loop kini tetap berjalan pada state layar `S_WIFI_DISCONN1` dan `S_WIFI_DISCONN2`. Sebelumnya state layar menggantikan mode RUN sehingga percobaan ulang, hitungan 30 detik, fallback AP, dan auto-heal tidak tercapai dan modul dapat macet permanen di layar disconnect. Ingestion Art-Net juga diteruskan selama state disconnect, dan pemilihan IP pada ArtPollReply kini memakai status koneksi WiFi aktual, bukan state layar.
9. **State layar mati dibersihkan (audit 8 Des 2026).** `S_DEV_CONN` (tanpa `case`) dan `S_MOD_CONN2` (tidak pernah disetel) dihapus. `S_WIFI_ERR` sekarang benar-benar ditampilkan selama 2 detik pada boot tanpa kredensial sebelum AP dibuka; cabang pending CONNECTING yang mati di `handleLCDAnimation()` dihapus.
10. **Drain UDP dibatasi (audit 8 Des 2026).** Loop penerimaan menguras maksimal 64 paket per putaran loop agar banjir paket tidak melaparkan penanganan web dan LCD. Argumen `WiFi.scanNetworks` diperjelas menjadi `(false, false)` sesuai signature core 4.0.0, dan scan juga ditolak selama state disconnect.
11. **Layar perpisahan diperpanjang (audit 8 Des 2026).** Handler simpan kredensial dan reset menahan layar `Module Connect!`/`WiFi Reset!` selama 1500 ms sebelum restart, sebelumnya 500 ms.

### Revisi 5.3 pasca-audit keamanan (8 Des 2026)

Berkas tetap `artnet_dmx_v5.txt`; label revisi source naik menjadi v5.3 dan field VersInfo pada ArtPollReply menjadi 5.3 (sebelumnya 5.2, label lama yang diwarisi baris v5 lama/v6). Revisi ini hardening keamanan dan pemeriksaan kegagalan tulis, tanpa perubahan perilaku DMX normal:

1. **Origin guard untuk endpoint mutasi.** `/connect`, `/reset`, dan `/reboot` menolak dengan 403 request browser yang Origin-nya bukan alamat modul sendiri (IP AP, IP STA, atau `zzlight.local`). Request tanpa header Origin (misalnya curl dari operator) tetap diterima. Ini memblokir form POST lintas situs sederhana dari website lain di browser operator.
2. **CORS wildcard dihapus.** Header `Access-Control-Allow-Origin: *` pada `/status` dan `/scan` diganti `Cache-Control: no-store`. Halaman monitor beroperasi same-origin sehingga tidak membutuhkan CORS.
3. **ArtPollReply dikirim ke port sumber peminta** (fallback 6454 bila nol) dan dibatasi minimal 100 ms antar-balasan untuk meredam banjir ArtPoll.
4. **Hasil tulis NVS diperiksa.** Handler `/connect` memverifikasi `begin` dan `putString` sebelum membalas sukses dan restart; handler `/reset` memverifikasi `begin` dan `clear`. Kegagalan dibalas 500 tanpa restart, dan kredensial pada variabel global hanya diperbarui sesudah tulis berhasil.
5. **Status AP jujur.** `/status` pada mode AP kini melaporkan `No Device` bila belum ada stasiun terhubung, sebelumnya selalu `Connected`.

Verifikasi revisi ini: logic test 92 pemeriksaan lulus tanpa gagal, host boundary test lulus, compile core 4.0.0 lulus (1.090.561 byte, 83%), Playwright lulus. Rincian pada `TEST.md` di root workspace (dokumen lokal, tidak dicerminkan).

### Ditambahkan di sekitar source

1. **Test host native untuk validasi panjang.** `firmware/tests/run_host_tests.ps1` mengekstrak helper produksi langsung dari source txt aktif, menyisipkannya ke file test, mengompilasinya dengan MSVC, dan menjalankan assertion batas: minimum dan maksimum lulus, nol dan nilai di luar rentang serta panjang ganjil dan payload terpotong ditolak. Karena helper diekstrak dari source produksi, test tidak bisa diam-diam menguji salinan yang berbeda.
2. **Script sinkron Arduino IDE** `tools/sync_to_arduino_ide.ps1` yang menyalin txt aktif ke sketchbook sebagai sketch bernama cocok, menolak menimpa salinan yang berbeda tanpa `-Force`, dan memverifikasi hash sesudah salin.
3. **Mode build tanpa board** pada flasher Windows (`-BuildOnly`) untuk pemeriksaan compile sebelum board dicolokkan.
4. **Banner versi pada kepala setiap txt v1 sampai v5**, **berkas changelog folder ini**, dan **verifier paritas yang sadar prefix** `artnet_dmx_*` pada `tools/verify_firmware_sync.py` beserta penyesuaiannya pada test Playwright dan test host.

### Dihapus

1. Registrasi rute ganda per mode dari v2 sampai v4.
2. Komentar banner dekoratif pada kepala source sebagai bagian perapihan gaya pada baris hardening.
3. Jalur percobaan dan kode sisa yang tidak lagi terpakai sebagai bagian dari penyatuan rute dan state.
4. Berkas `.ino` aktif dari kedua folder firmware dan cerminnya, berkas prompt dari kedua folder firmware, klaim kecepatan dan latensi yang tidak didukung pengukuran dari komentar versi sebelumnya, dan label versi ganda yang membuat satu source terbaca sebagai dua versi sekaligus.
5. **Berkas v5 lama dan nama berkas v6 lama** pada renumbering 8 Desember 2026: v5 lama dihapus karena bug payload terpotong dan kegagalan flash pada uji, v6 lama direname menjadi v5 aktif.

### Keterbatasan pada versi ini

1. **Batas yang tersisa bersifat fisik, bukan logika.** Bentuk sinyal break dan MAB, laju frame wire aktual, dan respons fixture belum diukur dengan instrumen pada v5. Angka 43,07 Hz adalah nominal hitungan desain dari konstanta periode; laju wire aktual belum diukur dengan osiloskop. Pembangun yang memakai modul ini untuk event tetap wajib memeriksa sinyal sekali jalan dengan fixture asli dan, bila tersedia, osiloskop atau logic analyzer pada jalur MAX485.
2. Library LCD versi 2.0.0 dengan garis bawah dipakai untuk core ESP32 3.x ke atas. Versi lama 1.1.2 masih bisa dikompilasi dengan peringatan pada banyak toolchain, tetapi metadata AVR-nya membuatnya ditandai tidak kompatibel oleh Arduino IDE modern.

### Kesiapan event menurut audit 7 Desember 2026

1. **Boot dan jaringan.** Tanpa kredensial modul membuka AP captive portal. Dengan kredensial yang benar modul masuk mode RUN dan mDNS aktif. Router yang hilang sesaat ditahan dengan frame terakhir sampai jendela blackout 10 detik, lalu lampu dipadamkan terkendali. Router yang hilang lama memicu AP darurat dengan penyembuhan latar belakang.
2. **Selama show.** Penerimaan paket di Core 1 dan transmisi DMX di Core 0 berjalan terpisah. Penyerang frame, broadcast ArtPoll, dan antrean paket padat tidak menyentuh buffer yang sedang ditransmisikan.
3. **Pengaman operator.** Scan WiFi ditolak selama mode RUN. Reset konfigurasi ditolak selama streaming aktif. Portal setup tetap terjangkau dari monitor untuk koreksi jaringan tanpa menyentuh show.

### Panduan upgrade pembangun

1. Dari v4 ke bawah: langsung lompat ke v5. Pembangun mendapat captive portal v4, discovery ArtPoll, triple buffering, dan seluruh hardening serta koreksi v5 sekaligus. Kredensial tersimpan dipertahankan karena namespace NVS yang sama sejak v2.
2. Dari v5 lama (berkas sudah dihapus): langsung ganti isi sketch dengan txt v5 baru. Wiring, pin, kredensial, dan alamat IP hasil DHCP tidak berubah. Satu-satunya perbedaan perilaku yang terlihat adalah paket malformed yang dulu ikut masuk kini dibuang, dan datagram raksasa tidak lagi mengotori paket sesudahnya.
3. Dari v1: wiring sama, tetapi kredensial harus disetel ulang satu kali lewat portal v5 karena v1 menyimpan kredensial dengan skema `WiFiManager`.
4. Library LCD: untuk core ESP32 3.x gunakan `LiquidCrystal_I2C` versi 2.0.0. Versi lama 1.1.2 masih bisa dikompilasi dengan peringatan pada banyak toolchain, tetapi metadata AVR-nya membuatnya ditandai tidak kompatibel oleh Arduino IDE modern.

## Jejak git ringkas

| Tanggal | Commit | Arti bagi folder firmware |
|:---|:---|:---|
| 2026-08-20 | `1eb1ac9` | Import awal. Txt v1 sampai v4 masuk bersama tutorial, firmware, skematik, foto, dan laporan. |
| 2026-08-20 | `6876a6d` | Penataan ulang workspace dengan PRD, REVIEW, dan laporan PDF. |
| 2026-10-19 | `cddd36f` | Baris sketch kerja mencapai v4 dengan periodic pacing dan penghitung paket. |
| 2026-11-12 | `2fcf160` | Triple buffering masuk pada baris v5 lama. |
| 2026-11-12 | `d53e8b9` | Registrasi rute satu kali dan ArtPollReply terverifikasi pada baris v5 lama. |
| 2026-11-12 | `e648bc2` | Subfolder sketch ganda yang redundan dihapus. |
| 2026-11-12 | `854ff36` | Txt v5 lama disimpan sebagai arsip historis (berkas ini dihapus pada renumbering 8 Desember 2026). |
| 2026-11-22 | `183c6ac` | Hardening v5 lama lanjutan: auto-heal AP, live-show guard, flasher. |
| 2026-11-26 | `5a77848` | Tautan ekosistem empat repo dan pemeriksa paritas firmware. |
| 2026-12-02 | `3a57e82` | Kontrak mirror dan aturan paritas firmware dikunci. |
| 2026-12-07 | `9ca639f` | Txt-only: `.ino` dihapus, v6 lama menjadi source aktif, flasher dan script sinkron dialihkan ke txt, sintaks esptool v5 diperbaiki. v6 lama dinomori ulang menjadi v5 pada 8 Desember 2026. |
| 2026-12-08 | commit renumbering | V5 lama dihapus (bug payload terpotong dan kegagalan flash pada uji), v6 lama direname menjadi v5; changelog, SYNC, dan tools diselaraskan ke penomoran baru. |

## Verifikasi yang tercatat untuk v5

1. Compile arduino-cli dengan core ESP32 3.3.12 dan board DOIT ESP32 DEVKIT V1 berhasil lewat folder staging bernama benar. Ukuran sketch tercatat 1.019.932 byte (77% memori program) dan variabel global 53.032 byte (16%) pada build isi logika yang sama sebelum banner versi ditambahkan.
2. Compile ulang dengan core ESP32 4.0.0 pada 8 Desember 2026 berhasil: sketch 1.089.465 byte (83%), variabel global 55.984 byte (17%). Flash manual pemilik di Arduino IDE 2.3.11 dengan core 4.0.0 juga berhasil (sketch 1.089.529 byte, semua segmen flash terverifikasi hash, hard reset sukses) sesudah sketch kosong pembersih terlebih dahulu.
3. Host test native menjalankan assertion batas terhadap helper produksi yang diekstrak dari txt aktif dan lulus untuk kasus minimum, maksimum, ganjil, terpotong, dan di luar rentang.
4. Uji fisik dengan QLC+ pada 8 Desember 2026: PAR LED menyala mengikuti Art-Net Universe 0 dan dinilai pemilik lebih responsif dibandingkan v4. Penilaian responsif ini adalah observasi pemilik, bukan pengukuran latensi terukur.
5. Paritas lima txt dan changelog antara folder ini dan cermin thesis terverifikasi dengan hash SHA-256, dan pemeriksa ekosistem lintas repo lulus termasuk paritas definisi fixture.
6. Audit logika dan pengujian host pada 8 Desember 2026 (`firmware/tests/run_logic_tests.ps1`): 84 pemeriksaan lulus tanpa gagal (validasi panjang, komposisi Port-Address, ekstraksi OpCode, escaping JSON, offset ArtPollReply, aritmetika pacing, dan model state machine reconnect) plus host test batas yang sudah ada. Suite Playwright web UI juga lulus 100% pada dua viewport. Rincian, temuan, dan risiko sisa dicatat pada `TEST.md` di root workspace (dokumen lokal, tidak dicerminkan).
7. Audit keamanan revisi 5.3 pada 8 Desember 2026: pemeriksaan keamanan baru (tanpa CORS wildcard, Origin guard pada endpoint mutasi, color throttle dan tujuan port sumber ArtPoll, pemeriksaan hasil tulis NVS, label revisi 5.3) lulus pada total 92 pemeriksaan logic test tanpa gagal, compile core 4.0.0 pada 1.090.561 byte (83%) dan variabel global 55.992 byte (17%), serta Playwright lulus. Rincian pada `TEST.md` di root workspace (dokumen lokal, tidak dicerminkan).
8. Bentuk sinyal DMX terukur dengan instrumen dinyatakan apa adanya: belum dilakukan untuk rilis ini.
