# COMPARE B | Tampilan LCD v4 vs v5 | ZZLIGHT ESP32 Art-Net DMX

Perbandingan khusus tampilan LCD 16x2 antara `artnet_dmx_v4.txt` dan `artnet_dmx_v5.txt`: teks persis setiap frame, animasi, durasi state, dan simulasi per skenario. Engine dibahas di `COMPARE-A.md`; screenshot tampilan web ada di `COMPARE-C.md`. Setiap kelompok frame pada dokumen ini diberi label `[v4]`, `[v5]`, atau `[v4+v5]` (konvensi lengkap pada bagian Cara membaca).

- v4: `D:\ANDREAS\PERSONAL\esp32-artnet-dmx\firmware\artnet_dmx_v4.txt` | 23.560 byte | 680 baris | SHA-256 `283128639452DECE7FEDF94D5A694AFD2B7DAF02C4211E663C6B4CC5F3493612`
- v5: `D:\ANDREAS\PERSONAL\esp32-artnet-dmx\firmware\artnet_dmx_v5.txt` label revisi 5.3 | 41.303 byte | 1.045 baris | SHA-256 `4F04F4C0BDF738EF052C2692915F685E176FB6D8BE0CCFF0292B51A17DF98AD3` (pasca-audit keamanan 8 Des 2026)
- Ukuran compile diukur 8 Des 2026 dengan arduino-cli dan core ESP32 4.0.0, board `esp32doit-devkit-v1`, library `LiquidCrystal_I2C` 2.0.0 dari sketchbook. Semua klaim waktu layar di dokumen ini turunan konstanta `delay()`/timer di source, bukan pengukuran osiloskop.

**Amendemen pasca-audit 8 Des 2026:** dokumen ini sudah diperbarui ke source v5 pasca-audit (hash pada metadata di atas; laporan audit 8 Des 2026 semula terpisah di `TEST.md` root workspace, dihapus pemilik pada 10 Des 2026, dan checklist verifikasi fisiknya dipindahkan ke Lampiran 2 di COMPARE-A.md). Cabang reconnect kini tetap berjalan pada state layar disconnect sehingga jalur fallback AP dan auto-heal tercapai lagi; `S_DEV_CONN` dan `S_MOD_CONN2` dihapus; `S_WIFI_ERR` kini tampil pada boot tanpa kredensial. Bagian yang masih berlabel historis menandai perilaku source sebelum perbaikan audit secara eksplisit. Nomor baris source v5 pada dokumen ini diselaraskan ke berkas v5.3 saat ini (1.045 baris): `DMXCoreTask` baris 373-422 (konstanta periode baris 370), `loop` baris 465-612, `sendArtPollReply` baris 615-694, `registerWebRoutes` baris 783-948, `setScreenState` baris 951-1015, `handleLCDAnimation` baris 1017-1045. Hardening 5.3 menambah baris sebelum fungsi-fungsi akhir, sehingga anchor pra-5.3 bergeser hingga puluhan baris. Revisi 5.3 pada hari yang sama menambahkan hardening keamanan non-LCD (Origin guard endpoint mutasi, penghapusan CORS wildcard, throttle dan tujuan port sumber ArtPollReply, pemeriksaan tulis NVS, VersInfo 5.3) tanpa mengubah isi simulasi LCD pada dokumen ini (hanya menggeser nomor baris fungsi sesudah titik sisip); rinciannya di subbab Revisi 5.3 pada `firmware/CHANGELOG.md`. Pada 10 Des 2026 dokumen induk dipecah menjadi tiga berkas: COMPARE-A.md (file ini, engine), COMPARE-B.md (LCD), dan COMPARE-C.md (web); inventaris frame B4A.11 ada di COMPARE-B.md, preview web ada di COMPARE-C.md, dan Lampiran 2 checklist H01-H10 tetap di COMPARE-A.md.

## Cara membaca dokumen ini (label v4 dan v5)

Dokumen ini khusus tampilan LCD 16x2. Setiap kelompok frame diberi label versi pada kalimat pengantarnya supaya tidak tertukar:

- `[v4]`: frame atau perilaku hanya pada v4.
- `[v5]`: frame atau perilaku hanya pada v5, termasuk v5 pasca-audit bila disebut pasca-audit.
- `[v4+v5]`: teks dan bentuk frame identik pada kedua versi; durasi boleh berbeda bila disebutkan.
- `[ilustrasi]`: bukan frame deterministik dari source (kasus LCD error/bus putus pada B4A.9).

Matriks skenario pada B4 memakai kolom `v4` dan `v5` pada setiap baris. Simulasi B4A mencantumkan label versi di awal urutan atau kelompok frame-nya. Dua tabel state pada B4A.11 dipisahkan tegas menjadi tabel frame v5 dan tabel frame v4.

Nama state yang sama belum tentu isinya sama. Peta perbedaan makna state:

| State | v4 | v5 |
|---|---|---|
| `S_BOOT` | `ZZLIGHT`/`PROJECT` diketik per huruf mulai kolom 5 | `ZZLIGHT`/`PROJECT` dicetak utuh mulai kolom 4 |
| `S_CONNECTING` | Teks sama, ditahan `delay(3000)` di dalam `changeScreen` | Teks baris 0 sama, tanpa delay (polling asosiasi di `connectWiFi`) |
| `S_WIFI_ERR` | `WiFi Not Connect` / `Connecting...` | `WiFi Not Set!` / `Switching AP...` |
| `S_AP_MODE` | Baris 1 selalu `192.168.4.1` | Baris 1 `192.168.4.1` atau `Device Connect!` mengikuti stasiun terhubung |
| `S_DEV_CONN` | Ada: `Device Connect!` / `Loading...` selama 3 detik blocking | Tidak ada (dihapus pada audit; keberadaan perangkat tampil lewat baris 1 beranda AP) |
| `S_MOD_CONN1` | `Module Connect!` / `Rebooting...` (simpan kredensial) | Teks sama (simpan kredensial) |
| `S_MOD_CONN2` | `Module Connect!` / `Loading...` (pemulihan reconnect) | Tidak ada (dihapus pada audit; pulih langsung ke RUN) |
| `S_RUN` | `ARTNET-DMX` + animasi `>` + IP STA | Sama |
| `S_WIFI_RST` | `WiFi Reset!` / `Rebooting...`, 3 detik | Teks sama, 1,5 detik di handler |
| `S_WIFI_DISCONN1` | Teks sama, tetapi `currentState` tetap RUN sehingga animasi `>` menimpa teks | Teks sama, `currentState` berubah, tanpa animasi overlay |
| `S_WIFI_DISCONN2` | `WiFi Disconnect!` / `Rebooting...`, lalu kredensial dihapus dan restart | `WiFi Disconnect!` / `Fallback to AP..`, lalu AP_STA tanpa hapus kredensial |
| `S_WIFI_FAIL` | `WiFi Failed!` / `Wrong Password..` | `WiFi Failed!` / `Starting AP Mode` |


## Vonis LCD singkat

Layar beranda RUN dan AP identik secara algoritmik pada kedua versi; perbedaan beranda hanya isi baris 1 AP (v4 selalu IP, v5 bisa `Device Connect!`). Keuntungan LCD v5 datang dari model non-blocking: boot jauh lebih cepat, tidak ada lagi pembekuan loop 3 detik per transisi layar, dan pemulihan WiFi singkat langsung ke RUN tanpa rangkaian Connecting/Module Connect. Satu regresi serius pada jalur WiFi hilang saat RUN ditemukan audit 8 Des 2026 dan sudah diperbaiki di source v5; bukti fisiknya masih drill H02 pada Lampiran 2 di `COMPARE-A.md`. State mati v5 (`S_DEV_CONN`, `S_MOD_CONN2`) sudah dihapus dan layar perpisahan simpan/reset kini 1,5 detik.


## Bagian B: LCD full compare per skenario

### B1. Arsitektur pengendali layar

| Aspek | v4: `changeScreen()` (baris 574-659) | v5: `setScreenState()` (baris 951-1015) |
|---|---|---|
| Model | Setiap ganti layar menulis layar lalu menahan eksekusi dengan `delay()` di dalam `changeScreen` itu sendiri | Menulis layar tanpa `delay()`; transisi tertunda dinyatakan sebagai hold duration + state berikutnya, dieksekusi `handleLCDAnimation()` dari loop |
| Dampak ke loop | Banyak state memblokir loop 3000 ms per panggilan: `server.handleClient()`, DNS captive portal, dan ingestion Art-Net berhenti selama delay | Loop tetap hidup; hanya penulisan LCD dan animasi yang terjadi, sisanya lanjut |
| Transisi otomatis | Tertulis sebagai panggilan berurutan di pemanggil (misalnya CONNECTING lalu MOD_CONN2 lalu RUN pada pemulihan) | Deklaratif: `setScreenState(S_WIFI_FAIL, 2500, S_AP_MODE)` berarti tampilkan gagal 2,5 detik, lalu `startAP()` otomatis |
| Keanehan khas | `S_WIFI_DISCONN1` adalah satu-satunya state yang tidak mengubah `currentState` (baris 575): layar berubah, mode tetap RUN | Semua state menetapkan `currentState`, termasuk state layar sementara; cabang reconnect dan ingestion kini secara eksplisit mencakup state disconnect agar state layar tidak menggerbang pemulihan (perbaikan audit 8 Des 2026) |

Penjelasan singkat dua baris terakhir adalah kunci hampir semua perbedaan skenario di bawah: v4 mencampur layar sebagai efek samping pemanggil, v5 menjadikannya state machine, tetapi v5 memakai satu variabel untuk dua pekerjaan (mode jaringan sekaligus tampilan), sedangkan v4 tidak sengaja memisahkannya khusus untuk state disconnect.

### B2. Inisialisasi dan bus I2C

- v4 (baris 308-310): `lcd.init()`, `lcd.backlight()`, `lcd.clear()`. Tidak ada `Wire.begin` eksplisit dan tidak ada timeout; inisialisasi bus mengikuti default library.
- v5 (baris 433-438): `Wire.begin(21, 22)` dan `Wire.setTimeOut(25)` lebih dulu, baru `lcd.init()`, `lcd.backlight()`, `lcd.clear()`.

Dampak: pada v5 transaksi I2C yang buntu karena kabel LCD lepas atau NACK dibatasi 25 ms per upaya oleh timeout eksplisit, sehingga loop jaringan punya plafon waktu tunggu. Pada v4 tidak ada plafon eksplisit di source; perilaku depends pada default core/library. Keduanya memakai alamat dan pin yang sama (PCF8574 `0x27`, SDA 21, SCL 22), dan urutan tampil sampai layar pertama sama-sama didahului inisialisasi, bukan sesudah jaringan.

### B3. Layar beranda RUN dan AP: bagian yang identik [v4+v5]

Animasi gelombang di kedua versi identik secara algoritmik (v4 baris 661-680, v5 baris 1026-1044 dalam `handleLCDAnimation()` baris 1017-1045): setiap 500 ms `animStep` naik 0 sampai 5 lalu berulang; pada kolom 10 baris 0 dicetak spasi lalu `animStep` karakter animasi dan sisanya spasi. Karakter AP adalah `)` dan karakter RUN adalah `>`. Judul `ARTNET-DMX` menempati kolom 0-9 sehingga animasi mulai tepat sesudah judul.

Perbedaan hanya pada baris kedua:

- RUN: keduanya sama persis, baris 1 adalah alamat IP STA dipad ke 16 karakter.
- AP: v4 selalu menampilkan `192.168.4.1`. v5 menampilkan `Device Connect!` selama ada stasiun terhubung dan kembali ke `192.168.4.1` saat stasiun kosong (lihat skenario Deteksi perangkat).

### B4. Matriks skenario per state

Durasi adalah total waktu state itu menahan tampilan dan/atau eksekusi menurut konstanta di source. Kolom tabel memakai label `v4` dan `v5` pada setiap baris skenario. Teks ditiru persis termasuk spasi pad-nya.

#### Skenario 1: Power-on sampai layar beranda

| Tahap | v4 | v5 |
|---|---|---|
| Boot splash | Ketik per huruf: `ZZLIGHT` di baris 0 kolom 5 lalu `PROJECT` di baris 1 kolom 5, jeda 150 ms per huruf, lalu tahan 900 ms. Total sekitar 3,0 detik memblokir | Kedua kata dicetak utuh sekaligus di kolom 4, lalu `delay(1000)` di setup. Total 1,0 detik |
| Tanpa kredensial tersimpan | Urutan: BOOT (3 dtk) lalu `Connecting...` (3 dtk) lalu `WiFi Not Connect` / `Connecting...` (3 dtk) lalu AP. Sekitar 9 detik sebelum layar AP, padahal tidak ada percobaan sambung yang dilakukan | Urutan pasca-audit: BOOT (1 dtk) lalu `WiFi Not Set!` / `Switching AP...` (2 dtk) lalu AP. Sekitar 3 detik sebelum layar AP, dengan layar penjelasan yang akurat |
| Dengan kredensial, berhasil | BOOT 3 dtk, `Connecting...` 3 dtk, lalu polling asosiasi sampai 10 detik (langkah 500 ms) dengan layar beku di Connecting, lalu `Module Connect!` / `Loading...` 3 dtk, baru RUN. Minimum sekitar 9 detik + waktu asosiasi | BOOT 1 dtk, `Connecting...` tanpa delay, polling sampai 8 detik (langkah 100 ms) dengan layar beku, lalu langsung RUN. Minimum sekitar 1 detik + waktu asosiasi |

Dampak: v5 mencapai kondisi siap jaringan sekitar 5 sampai 8 detik lebih cepat pada boot normal. Waktu polling yang lebih halus di v5 (100 ms vs 500 ms) memangkas kelebihan tunggu sesudah router menerima asosiasi paling banyak sekitar 400 ms. Selama polling asosiasi, kedua versi membekukan loop sepenuhnya (keduanya `while` di `connectWiFi()`), sehingga web server dan penerimaan Art-Net tidak jalan sampai hasil asosiasi diputuskan; layar yang beku adalah `Connecting...` di keduanya.

#### Skenario 2: Password salah atau router tidak menjawab saat boot

| Aspek | v4 | v5 |
|---|---|---|
| Layar | `WiFi Failed!` / `Wrong Password..`, ditahan `delay(3000)` di dalam `changeScreen` | `WiFi Failed!` / `Starting AP Mode`, ditahan 2500 ms secara non-blocking lalu loop memanggil `startAP()` |
| Sesudahnya | `startAP()` dipanggil langsung dari `connectWiFi()`; mode AP murni | `startAP()` memilih `WIFI_AP_STA` karena kredensial tersimpan tetap ada |
| Pemulihan | Tidak ada percobaan STA latar belakang; operator harus membetulkan lewat portal lalu reboot/restart alur | Loop AP mencoba `WiFi.begin` kredensial tersimpan setiap 15 detik; bila tersambung, berpindah sendiri ke RUN dan mendaftarkan mDNS ulang |
| Kredensial | Tetap tersimpan | Tetap tersimpan |

Dampak: v5 memberi jalan pulang otomatis dari salah password sesaat (mis. router baru saja reboot) tanpa menyentuh perangkat; v4 meminta intervensi operator. Teks baris kedua v5 lebih jujur terhadap akibatnya karena memang yang terjadi berikutnya adalah AP, sedangkan v4 menulis `Wrong Password..` untuk semua sebab gagal termasuk router mati.

#### Skenario 3: Belum ada kredensial (boot pertama / sesudah reset pabrik)

| Aspek | v4 | v5 |
|---|---|---|
| Urutan layar | BOOT, Connecting, lalu `WiFi Not Connect` / `Connecting...` 3 detik, baru AP | BOOT, lalu `WiFi Not Set!` / `Switching AP...` 2 detik, baru AP |
| Judul tidak-ada-kredensial | `WiFi Not Connect` (baris 1) + `Connecting...` (baris 2) | State `S_WIFI_ERR` dengan teks `WiFi Not Set!` / `Switching AP...`, kini disetel `setup()` pada jalur tanpa kredensial dengan hold 2000 ms ke AP (perbaikan audit; sebelumnya tidak tercapai) |

Dampak: sesudah audit, v5 memberi layar penjelasan yang akurat selama 2 detik dan tetap mencapai AP jauh lebih cepat daripada urutan 9 detik v4. Teks v4 menyesatkan karena baris keduanya `Connecting...` padahal tidak ada percobaan sambung; teks v5 menyatakan keadaan sebenarnya (belum disetel, beralih ke AP).

#### Skenario 4: Perangkat HP/laptop terhubung ke AP (`ARTNET-DMX`)

| Aspek | v4 | v5 |
|---|---|---|
| Peristiwa terhubung | Layar penuh diganti `Device Connect!` / `Loading...` selama `delay(3000)`, sesudah itu kembali ke layar AP. Loop beku 3 detik | Tanpa ganti layar penuh; loop hanya menulis ulang baris 1 menjadi `Device Connect!`, tanpa `delay()` |
| Peristiwa terputus | Tidak ada penanganan khusus; layar AP memang sudah menampilkan IP | Baris 1 dikembalikan menjadi `192.168.4.1` seketika |
| State khusus | State `S_DEV_CONN` dipakai | State `S_DEV_CONN` sudah dihapus dari enum pada audit 8 Des 2026; peristiwa perangkat ditangani penulisan baris 1 di atas, bukan state layar |

Dampak: v5 menghilangkan pembekuan 3 detik setiap HP bergabung ke AP (pada v4, saat captive portal paling sibuk justru loop berhenti 3 detik). Harga yang dibayar adalah hilangnya momen penekanan visual "ada perangkat masuk"; sebagai gantinya baris kedua AP secara permanen menampilkan status perangkat selama terhubung, yang untuk pemantauan justru lebih informatif.

#### Skenario 5: RUN normal dan frame DMX mengalir

Kedua versi menampilkan layar yang sama: judul `ARTNET-DMX`, animasi `>` di ujung baris 0, dan IP STA di baris 1, diperbarui dengan animasi 500 ms. Tidak ada indikator lalu lintas paket di LCD pada kedua versi (jumlah paket hanya ada di `/status` v5). Perbedaan yang terlihat operator bukan di teks, melainkan di balik layar: loop v4 dapat tertahan oleh delay layar pada transisi lain, sedangkan loop v5 mengalirkan antrean UDP tiap iterasi. Pada kondisi stabil tanpa transisi, layar kedua versi berperilaku identik.

#### Skenario 6: WiFi hilang sesaat saat RUN (router reboot atau hilang sesaat)

| Aspek | v4 | v5 |
|---|---|---|
| Layar saat putus | `WiFi Disconnect!` / `Reconnecting...` tanpa delay; `currentState` sengaja **tetap RUN** karena guard baris 575, sehingga animasi gelombang RUN tetap menimpa kolom 10-15 baris 0 (`>>>>>` sesekali menimpa teks judul disconnect) dan mesin reconnect terus berputar | Teks sama; `currentState` berubah menjadi `S_WIFI_DISCONN1`, tetapi cabang reconnect dan ingestion kini secara eksplisit mencakup state disconnect sehingga logika pemulihan tetap berjalan selama layar outage tampil (perbaikan audit) |
| Ingestion Art-Net | Tetap aktif karena state mode tetap RUN; frame terakhir ditahan, blackout otomatis 10 detik dari task DMX bila paket berhenti | Tetap aktif pada RUN/AP/DISCONN1/DISCONN2; selama radio putus tidak ada paket masuk, frame terakhir ditahan task DMX sampai blackout 10 detik, lampu padam terkendali |
| Percobaan ulang | `WiFi.reconnect()` setiap putaran loop | `WiFi.reconnect()` dibatasi satu percobaan per 3 detik selama DISCONN1 |
| Bila tersambung kembali | Rangkaian layar CONNECTING 3 dtk lalu `Module Connect!` / `Loading...` 3 dtk lalu RUN: loop beku total 6 detik sesudah radio sebenarnya sudah pulih | Langsung `setScreenState(S_RUN)` tanpa layar perantara |

Dampak pada jalur happy path: v5 pulih instan di layar; v4 membekukan jaringan 6 detik ekstra hanya untuk pertunjukan layar. Sesudah perbaikan audit, jalur pulih singkat v5 ini tercapai karena cabang reconnect tetap hidup selama state disconnect (verifikasi fisik H02/H03 pada Lampiran 2 di COMPARE-A.md).

#### Skenario 7: WiFi hilang lebih dari 30 detik saat RUN

Ini jalur yang paling berbeda dan merupakan temuan kritis yang sudah diperbaiki oleh audit 8 Des 2026.

- v4: sesudah 30 detik pada layar `WiFi Disconnect!` / `Reconnecting...`, layar berganti menjadi `WiFi Disconnect!` / `Rebooting...` selama 3 detik, lalu source menjalankan `prefs.clear()` dan `ESP.restart()`. Modul reboot tanpa kredensial dan membuka AP setup dari nol.
- v5 pasca-audit (aktual): sesudah 30 detik pada layar disconnect, layar berganti menjadi `WiFi Disconnect!` / `Fallback to AP..` selama 2000 ms, lalu loop memanggil `startAP()`; kredensial dipertahankan, radio berada pada mode AP_STA, dan percobaan latar belakang tiap 15 detik berlanjut sampai auto-heal ke RUN bila router kembali.

Status perbaikan audit: pada source sebelum audit jalur v5 di atas tidak tercapai. Masuknya `S_WIFI_DISCONN1` mengubah state keluar dari blok RUN sehingga percobaan ulang, hitungan 30 detik, fallback AP, dan pemulihan RUN tidak pernah dieksekusi lagi; LCD dapat membeku permanen di pesan disconnect. Perbaikan memasukkan `S_WIFI_DISCONN1` dan `S_WIFI_DISCONN2` ke cabang reconnect dan ingestion loop dengan guard transisi tunggal ke DISCONN2, sehingga logika pemulihan tetap berjalan selama state layar disconnect tampil. Model state machine pada logic test T14 (laporan audit 8 Des 2026) memvalidasi gerbang lama macet dan gerbang baru mencapai fallback lalu RUN; animasi tetap hanya menggambar pada RUN/AP sejati sehingga keuntungan v5 (tidak menimpa teks disconnect seperti v4) dipertahankan tanpa mengembalikan guard khusus v4.

Catatan batas bukti: perilaku pasca-perbaikan di atas terbukti pada source dan model logic test. Skenario putus-30-detik belum diuji fisik pada hardware pasca-flash ulang; verifikasi pemilik H02/H03 pada Lampiran 2 di COMPARE-A.md adalah mencabut router saat RUN dan mengamati layar serta `/status` selama 60 detik.

#### Skenario 8: Simpan kredensial baru dari portal (`/connect`)

| Aspek | v4 | v5 |
|---|---|---|
| Layar | `Module Connect!` / `Rebooting...` dengan `delay(3000)` setelah respons HTTP dikirim, lalu `ESP.restart()` | Teks sama lewat `S_MOD_CONN1` (state `S_MOD_CONN2` sudah dihapus pada audit), lalu `delay(1500)` di handler, lalu `ESP.restart()` |
| Validasi | SSID/password apa pun diterima dan ditulis | Panjang divalidasi; yang tidak valid dibalas 400 tanpa menyentuh layar |
| Waktu baca operator | 3 detik penuh untuk membaca pesan | 1,5 detik (diperpanjang dari 0,5 detik pada audit); cukup terbaca sebagai penanda perpisahan, lebih singkat dari v4 |

Dampak: perilaku jaringan akhir sama (restart dan boot dengan kredensial baru). Keterbacaan momen perpisahan v5 kini mendekati v4 tanpa jeda penuh 3 detik. Hold non-blocking dengan restart dari loop tetap tercatat sebagai penyempurnaan opsional di B5.

Catatan state: di v5 pasca-audit tidak ada lagi `S_MOD_CONN2`; pemulihan STA sukses pada boot langsung ke RUN, dan satu-satunya pemanggil `S_MOD_CONN1` adalah handler simpan kredensial. Pada source sebelum audit, case gabungan `S_MOD_CONN1`/`S_MOD_CONN2` menulis teks `Rebooting...` untuk keduanya, sedangkan `S_MOD_CONN2` v4 bertuliskan `Loading...`.

#### Skenario 9: Reset WiFi dari web (`/reset`) dan reboot modul (`/reboot`)

| Aspek | v4 | v5 |
|---|---|---|
| `/reset` layar | `WiFi Reset!` / `Rebooting...` 3 detik, lalu restart | Teks sama, 1,5 detik di layar (diperpanjang dari 0,5 detik pada audit), lalu restart |
| `/reset` saat show berjalan | Tetap menghapus kredensial dan restart di tengah streaming | Membalas 409 dan tidak menyentuh layar bila frame valid diterima kurang dari 3 detik lalu |
| `/reboot` | Tanpa perubahan layar, `delay(500)` lalu restart | Sama persis |

Dampak: untuk reset, keterbacaan layar perpisahan kini sama dengan skenario 8 (1,5 detik). Nilai tambah v5 bukan di layar melainkan penolakan reset di tengah show, yang mencegah kecelakaan operator mematikan konfigurasi saat lampu sedang live.

### B4A. Simulasi tampilan LCD full v4 vs v5

Konvensi simulasi: setiap frame adalah layar fisik 16 kolom x 2 baris. Spasi di dalam border adalah karakter nyata yang ditulis source, termasuk padding akhir. Teks di dalam frame disalin dari string literal source. Durasi adalah penjumlahan konstanta `delay()` atau hold timer di source. Label "aktual" berarti jalur tercapai pada call graph saat ini; label "naskah, tidak tercapai" berarti frame ada di switch tetapi tidak dapat dicapai dari pemanggil mana pun pada jalur skenario itu. Label versi dicantumkan pada kalimat pengantar setiap kelompok frame: `[v4]` hanya v4, `[v5]` hanya v5, `[v4+v5]` identik di kedua versi, dan `[ilustrasi]` bukan frame deterministik source.

#### B4A.1 Animasi beranda RUN dan AP (identik di kedua versi)

Setiap 500 ms `animStep` berjalan 0 sampai 5 lalu kembali ke 0. Animasi hanya menulis kolom 10 sampai 15 baris 0. Karakter RUN adalah `>`, karakter AP adalah `)`. Kedua belas frame pada subbab ini berlabel `[v4+v5]`: frame RUN memakai `>` dan frame AP memakai `)`.

Step 0, area animasi dikosongkan:

```text
+----------------+
|ARTNET-DMX      |
|192.168.1.50    |
+----------------+
```

```text
+----------------+
|ARTNET-DMX      |
|192.168.4.1     |
+----------------+
```

Step 1 (` ` + 1 karakter + 4 spasi):

```text
+----------------+
|ARTNET-DMX >    |
|192.168.1.50    |
+----------------+
```

```text
+----------------+
|ARTNET-DMX )    |
|192.168.4.1     |
+----------------+
```

Step 2 (` ` + 2 karakter + 3 spasi):

```text
+----------------+
|ARTNET-DMX >>   |
|192.168.1.50    |
+----------------+
```

```text
+----------------+
|ARTNET-DMX ))   |
|192.168.4.1     |
+----------------+
```

Step 3 (` ` + 3 karakter + 2 spasi):

```text
+----------------+
|ARTNET-DMX >>>  |
|192.168.1.50    |
+----------------+
```

```text
+----------------+
|ARTNET-DMX )))  |
|192.168.4.1     |
+----------------+
```

Step 4 (` ` + 4 karakter + 1 spasi):

```text
+----------------+
|ARTNET-DMX >>>> |
|192.168.1.50    |
+----------------+
```

```text
+----------------+
|ARTNET-DMX )))) |
|192.168.4.1     |
+----------------+
```

Step 5 (` ` + 5 karakter, tanpa spasi akhir):

```text
+----------------+
|ARTNET-DMX >>>>>|
|192.168.1.50    |
+----------------+
```

```text
+----------------+
|ARTNET-DMX )))))|
|192.168.4.1     |
+----------------+
```

Sesudah step 5 frame kembali ke step 0. Contoh IP STA memakai `192.168.1.50` hanya sebagai contoh panjang; isi baris 1 RUN selalu IP STA aktual. Pada AP, baris 1 berubah antara IP dan status perangkat seperti disimulasikan pada B4A.5.

#### B4A.2 Skenario boot berhasil tersambung ke router

**[v4]** Urutan v4 (aktual, total penundaan layar sekitar 3 detik untuk splash + 3 detik Connecting sebelum polling asosiasi):

```text
+----------------+
|                |
|                |
+----------------+
```

Titik awal sesudah `lcd.clear()` di `changeScreen(S_BOOT)`.

Mode ketik v4 mencetak satu huruf lalu `delay(150)` pada kolom `5+i` (baris 582-583), jadi setiap frame berikut adalah tampilan sesudah huruf ke-n dicetak. Keempat belas frame perantara (7 huruf `ZZLIGHT` lalu 7 huruf `PROJECT`) ditampilkan lengkap:

```text
ZZLIGHT huruf 1/7:
+----------------+
|     Z          |
|                |
+----------------+
ZZLIGHT huruf 2/7:
+----------------+
|     ZZ         |
|                |
+----------------+
ZZLIGHT huruf 3/7:
+----------------+
|     ZZL        |
|                |
+----------------+
ZZLIGHT huruf 4/7:
+----------------+
|     ZZLI       |
|                |
+----------------+
ZZLIGHT huruf 5/7:
+----------------+
|     ZZLIG      |
|                |
+----------------+
ZZLIGHT huruf 6/7:
+----------------+
|     ZZLIGH     |
|                |
+----------------+
ZZLIGHT huruf 7/7:
+----------------+
|     ZZLIGHT    |
|                |
+----------------+
PROJECT huruf 1/7:
+----------------+
|     ZZLIGHT    |
|     P          |
+----------------+
PROJECT huruf 2/7:
+----------------+
|     ZZLIGHT    |
|     PR         |
+----------------+
PROJECT huruf 3/7:
+----------------+
|     ZZLIGHT    |
|     PRO        |
+----------------+
PROJECT huruf 4/7:
+----------------+
|     ZZLIGHT    |
|     PROJ       |
+----------------+
PROJECT huruf 5/7:
+----------------+
|     ZZLIGHT    |
|     PROJE      |
+----------------+
PROJECT huruf 6/7:
+----------------+
|     ZZLIGHT    |
|     PROJEC     |
+----------------+
PROJECT huruf 7/7:
+----------------+
|     ZZLIGHT    |
|     PROJECT    |
+----------------+
```

Sesudah huruf terakhir `PROJECT` dicetak dan delay 150 ms terakhir lewat, frame lengkap yang sama (frame `PROJECT` huruf 7/7 di atas) ditahan `delay(900)` oleh source v4 (total splash 3,0 detik).

Layar v4 berikutnya adalah Connecting, ditahan `delay(3000)` di dalam `changeScreen` sebelum `connectWiFi()` bahkan dimulai:

```text
+----------------+
|Connecting...   |
|                |
+----------------+
```

Sesudah 3 detik itu, `connectWiFi()` melakukan polling blocking sampai 10 detik dengan langkah `delay(500)`. Layar selama polling persis frame Connecting di atas; tidak ada animasi titik yang berubah.

Bila asosiasi berhasil, v4 menampilkan state `S_MOD_CONN2` selama 3 detik blocking:

```text
+----------------+
|Module Connect! |
|Loading...      |
+----------------+
```

Lalu layar beranda RUN pada B4A.1.

**[v5]** Urutan v5 (aktual): splash dicetak utuh sekaligus tanpa ketik per huruf, di kolom 4, lalu `delay(1000)` di `setup()`:

```text
+----------------+
|    ZZLIGHT     |
|    PROJECT     |
+----------------+
```

Lalu Connecting tanpa delay pendahuluan. Selama polling asosiasi blocking sampai 8 detik dengan langkah `delay(100)`, layar tetap:

```text
+----------------+
|Connecting...   |
|                |
+----------------+
```

Bila berhasil, v5 langsung ke beranda RUN pada B4A.1. Tidak ada frame `Module Connect!` / `Loading...` pada jalur sukses boot v5.

#### B4A.3 Skenario boot tanpa kredensial tersimpan

**[v4]** Urutan v4 setelah splash B4A.2: Connecting 3 detik, lalu:

```text
+----------------+
|WiFi Not Connect|
|Connecting...   |
+----------------+
```

Frame di atas adalah `S_WIFI_ERR` v4, ditahan 3 detik, lalu `startAP()` menggantinya dengan beranda AP pada B4A.1 (baris 1 `192.168.4.1`).

**[v5]** Urutan v5 pasca-audit setelah splash B4A.2: layar berikut ditampilkan selama 2000 ms lewat hold `S_WIFI_ERR`, lalu loop menjalankan `startAP()` dan beranda AP pada B4A.1:

```text
+----------------+
|WiFi Not Set!   |
|Switching AP... |
+----------------+
```

Status jalur: aktual pada boot tanpa kredensial pasca-audit (`setup()` menyetel `setScreenState(S_WIFI_ERR, 2000, S_AP_MODE)`). Pada source sebelum audit layar ini tidak tercapai dari jalur boot karena satu-satunya pemanggilnya adalah cabang timer `pendingNextState == S_CONNECTING` yang tidak pernah disetel pemanggil mana pun.

#### B4A.4 Skenario gagal asosiasi saat boot (password salah / router tidak menjawab)

**[v4]** Sesudah frame Connecting pada B4A.2, v4 menampilkan:

```text
+----------------+
|WiFi Failed!    |
|Wrong Password..|
+----------------+
```

Frame v4 ditahan `delay(3000)`, lalu `startAP()` menampilkan beranda AP. Tidak ada percobaan STA latar belakang sesudahnya; layar tetap beranda AP sampai operator membetulkan kredensial dan restart alur.

**[v5]** Frame v5 untuk kegagalan yang sama:

```text
+----------------+
|WiFi Failed!    |
|Starting AP Mode|
+----------------+
```

Frame v5 ditahan 2500 ms secara non-blocking, lalu loop menjalankan `startAP()` dan menampilkan beranda AP. Karena kredensial tersimpan dipertahankan dan mode AP memakai `WIFI_AP_STA`, loop mencoba lagi `WiFi.begin` tiap 15 detik di latar belakang. Selama percobaan latar belakang itu LCD tidak berubah; tidak ada frame Connecting berkedip. Layar tetap beranda AP berikut sampai percobaan berhasil, lalu langsung beranda RUN:

```text
+----------------+
|ARTNET-DMX      |
|192.168.4.1     |
+----------------+
```

```text
+----------------+
|ARTNET-DMX      |
|192.168.1.50    |
+----------------+
```

#### B4A.5 Skenario perangkat bergabung dan terputus dari AP

**[v4]** Sesudah HP bergabung, beranda AP diganti penuh selama 3 detik blocking:

```text
+----------------+
|Device Connect! |
|Loading...      |
+----------------+
```

Sesudah 3 detik source kembali ke beranda AP dengan baris 1 IP. Peristiwa terputus tidak punya layar khusus di v4; beranda AP memang sudah menampilkan IP.

**[v5]** Tidak ada pergantian layar penuh. Hanya baris 1 yang ditulis ulang oleh loop pemantau stasiun v5. Sebelum perangkat bergabung (animasi baris 0 tetap berjalan):

```text
+----------------+
|ARTNET-DMX ))   |
|192.168.4.1     |
+----------------+
```

Selama perangkat terhubung, baris 1 persisten menampilkan status perangkat sementara animasi baris 0 terus berjalan dengan karakter AP `)`. Keenam step animasi selama perangkat terhubung:

```text
+----------------+
|ARTNET-DMX      |
|Device Connect! |
+----------------+
```

```text
+----------------+
|ARTNET-DMX )    |
|Device Connect! |
+----------------+
```

```text
+----------------+
|ARTNET-DMX ))   |
|Device Connect! |
+----------------+
```

```text
+----------------+
|ARTNET-DMX )))  |
|Device Connect! |
+----------------+
```

```text
+----------------+
|ARTNET-DMX )))) |
|Device Connect! |
+----------------+
```

```text
+----------------+
|ARTNET-DMX )))))|
|Device Connect! |
+----------------+
```

Sesudah perangkat terputus, baris 1 kembali menjadi IP dan siklus animasi AP yang sama dari B4A.1 berlanjut (contoh step 4):

```text
+----------------+
|ARTNET-DMX )))) |
|192.168.4.1     |
+----------------+
```

Pada source sebelum audit, state `S_DEV_CONN` v5 tidak punya `case`: bila disetel paksa, `setScreenState` tetap menjalankan `lcd.clear()` lalu jatuh ke `default`, sehingga layar kosong berikut yang akan tampil. Pada source pasca-audit state ini sudah dihapus dari enum sehingga frame kosong tersebut tidak dapat diminta oleh kode; simulasi berikut dipertahankan sebagai catatan perilaku lama:

```text
+----------------+
|                |
|                |
+----------------+
```

#### B4A.6 Skenario simpan kredensial, reset WiFi, dan reboot dari web

**[v4+v5, teks sama]** Simpan kredensial (`/connect`): teks layar sama di kedua versi.

```text
+----------------+
|Module Connect! |
|Rebooting...    |
+----------------+
```

Durasi tampil sebelum restart berbeda: v4 menahan 3 detik di dalam `changeScreen`, v5 pasca-audit menahan `delay(1500)` di handler sesudah `setScreenState` (sebelumnya 500 ms). Pada kedua versi respons HTTP sudah dikirim sebelum jeda ini. Sesudah restart, urutan boot pada B4A.2 atau B4A.3 berjalan lagi dan LCD sempat kosong sesudah daya/brief reset sebelum `lcd.init()` dan splash pertama.

**[v4+v5, teks sama]** Reset konfigurasi (`/reset`): teks layar sama di kedua versi.

```text
+----------------+
|WiFi Reset!     |
|Rebooting...    |
+----------------+
```

Durasi tampil: v4 3 detik, v5 pasca-audit 1,5 detik sebelum restart (sebelumnya 0,5 detik). Pengecualian v5: bila frame DMX valid diterima kurang dari 3 detik lalu dan state adalah RUN, handler membalas HTTP 409 tanpa mengubah layar sama sekali. Layar tetap beranda RUN ini:

```text
+----------------+
|ARTNET-DMX >>>  |
|192.168.1.50    |
+----------------+
```

**[v4+v5]** Reboot modul (`/reboot`): kedua versi tidak mengubah layar sama sekali; `delay(500)` lalu restart dengan frame beranda yang ada tetap tampil sampai chip reset.

#### B4A.7 Skenario WiFi hilang sesaat saat RUN, lalu pulih sendiri

**[v4+v5]** Frame dasar disconnect sama di kedua versi:

```text
+----------------+
|WiFi Disconnect!|
|Reconnecting... |
+----------------+
```

**[v4]** Perilaku v4: karena `S_WIFI_DISCONN1` tidak mengubah `currentState`, animasi RUN yang sama dari B4A.1 tetap menggambar di kolom 10-15 baris 0 setiap 500 ms dan menimpa akhir teks disconnect. Keenam varian frame penuh selama disconnect v4 (baris 1 tetap `Reconnecting... `):

```text
step 0 (enam spasi menimpa sisa teks):
+----------------+
|WiFi Disco      |
|Reconnecting... |
+----------------+
step 1:
+----------------+
|WiFi Disco >    |
|Reconnecting... |
+----------------+
step 2:
+----------------+
|WiFi Disco >>   |
|Reconnecting... |
+----------------+
step 3:
+----------------+
|WiFi Disco >>>  |
|Reconnecting... |
+----------------+
step 4:
+----------------+
|WiFi Disco >>>> |
|Reconnecting... |
+----------------+
step 5, lalu kembali ke step 0:
+----------------+
|WiFi Disco >>>>>|
|Reconnecting... |
+----------------+
```

Bila radio pulih, v4 menjalankan rangkaian layar blocking berikut: Connecting 3 detik (frame pada B4A.2), lalu:

```text
+----------------+
|Module Connect! |
|Loading...      |
+----------------+
```

ditahan 3 detik, baru beranda RUN. Total pembekuan layar sesudah radio pulih sekitar 6 detik.

**[v5]** Perilaku v5 pasca-audit: frame dasar disconnect tampil tanpa animasi, karena animasi hanya menggambar pada RUN/AP sejati, dan baris 0 tetap utuh. Cabang reconnect kini tetap berjalan selama `S_WIFI_DISCONN1` dengan percobaan ulang tiap 3 detik, ingestion Art-Net juga diteruskan, dan bila radio pulih sebelum 30 detik layar langsung kembali ke beranda RUN tanpa rangkaian Connecting/Module Connect. Selama radio masih putus, frame yang tampil memang frame berikut (state menunggu pemulihan, bukan macet):

```text
+----------------+
|WiFi Disconnect!|
|Reconnecting... |
+----------------+
```

#### B4A.8 Skenario WiFi hilang lebih dari 30 detik saat RUN

**[v4]** Simulasi v4 (aktual, berurutan):

1. Beranda RUN (`ARTNET-DMX` + animasi `>`, IP di baris 1).
2. Frame `WiFi Disconnect!` / `Reconnecting...` dengan animasi menimpa kolom akhir seperti B4A.7, selama percobaan ulang, sampai 30 detik.
3. Frame berikut ditampilkan dengan `delay(3000)`:

```text
+----------------+
|WiFi Disconnect!|
|Rebooting...    |
+----------------+
```

4. Source menghapus kredensial (`prefs.clear()`) lalu restart. LCD reset, lalu urutan boot tanpa kredensial v4 pada B4A.3 berjalan: splash ketik, Connecting, `WiFi Not Connect`, beranda AP.

**[v5]** Simulasi v5 pasca-audit (aktual, berurutan):

1. Beranda RUN.
2. Frame `WiFi Disconnect!` / `Reconnecting...` masuk; percobaan ulang radio berjalan tiap 3 detik di balik layar yang sama. Pada 10 detik titik blackout DMX tercapai tanpa perubahan LCD.
3. Sesudah 30 detik putus, frame berikut tampil selama 2000 ms sebagai jembatan ke fallback AP.
4. Loop menjalankan `startAP()` dan beranda AP tampil dengan kredensial tersimpan dipertahankan pada mode AP_STA.
5. Percobaan latar belakang tiap 15 detik tidak mengubah LCD selama radio masih putus. Bila router kembali, modul berpindah sendiri ke beranda RUN (auto-heal) tanpa restart dan tanpa mengetik ulang kredensial.

Frame transisi pada langkah 3 adalah isi `case S_WIFI_DISCONN2` v5:

```text
+----------------+
|WiFi Disconnect!|
|Fallback to AP..|
+----------------+
```

Status jalur: aktual pasca-audit dari kehilangan WiFi saat RUN. Pada source sebelum audit frame ini tidak tercapai dari jalur tersebut karena cabang yang menyetelnya berada di blok `currentState == S_RUN`, sedangkan masuknya `S_WIFI_DISCONN1` sudah mengubah state keluar dari blok tersebut (trap B5 nomor 1 versi lama). Urutan lanjutannya adalah beranda AP lalu percobaan latar belakang tiap 15 detik dan auto-heal ke beranda RUN seperti B4A.4; verifikasi fisiknya adalah drill H02 pada Lampiran 2 di COMPARE-A.md.

#### B4A.9 Skenario LCD error / bus I2C terputus di tengah transisi

Simulasi perilaku layar pada kabel LCD lepas tidak deterministik karena titik putusnya transaksi I2C menentukan apakah suatu `lcd.clear()` atau `lcd.print()` sempat menembus PCF8574. Yang dapat disimpulkan dari source:

- **[v4]** `changeScreen()` mulai dengan `lcd.clear()` lalu menulis baris demi baris dengan `delay()` di antaranya. Bila bus macet pada transaksi clear atau tulis, frame yang tersisa dapat berupa layar kosong, frame lama, atau campuran baris lama dan baru; loop dapat tertahan pada panggilan Wire karena tidak ada timeout eksplisit di source v4.
- **[v5]** transaksi dibatasi `Wire.setTimeOut(25)` sejak `setup()` (baris 433-434). Bila transaksi gagal/timeout, loop tidak dijanjikan bebas distorsi visual, tetapi penundaan per transaksi aktivasi dibatasi oleh timeout tersebut dan transisi state berikutnya tetap dapat menggambar ulang frame penuh sesudahnya.

**[ilustrasi v5]** Frame contoh untuk v5 pada kegagalan total yang persisten adalah frame terakhir yang berhasil ditulis tetap membeku, misalnya beranda RUN berikut, sementara jaringan internal dapat terus berubah tanpa tercermin di LCD:

```text
+----------------+
|ARTNET-DMX >>>>>|
|192.168.1.50    |
+----------------+
```

Frame contoh di atas adalah ilustrasi frame terakhir, bukan jaminan tampilan sesudah kegagalan bus fisik.

#### B4A.10 Peta singkatan simulasi

| Kode | Arti |
|---|---|
| Aktual | Transisi tercapai oleh call graph source saat ini |
| Naskah, tidak tercapai | Isi `case` ada di source, tetapi pemanggil pada jalur skenario itu tidak ada atau sudah terhalang state lain |
| Membeku | Frame yang sama tetap tampil karena tidak ada transisi loop berikutnya pada jalur itu |
| Animasi berlanjut | Frame baris 0 berubah tiap 500 ms menurut step pada B4A.1, isi lain tetap |

#### B4A.11 Inventaris lengkap frame LCD v4+v5 (audit kelengkapan)

Inventaris ini diturunkan dengan menenumerasi setiap panggilan `lcd.clear()`, `lcd.setCursor()`, dan `lcd.print()` di kedua source. Di v5 panggilan itu hanya ada di `setup()` baris 436-438, loop pemantau stasiun baris 604-608, `setScreenState()` baris 957-1010, dan animasi baris 1033-1041. Di v4 hanya ada di `setup()` baris 308-310, `changeScreen()` baris 578-657, dan animasi baris 668-677. Tidak ada penulisan LCD lain di kedua source.

Frame tertahan v5 (semua `case` di `setScreenState()` baris 951-1015):

| State v5 | Baris 0 | Baris 1 | Cara tampil | Simulasi |
|---|---|---|---|---|
| `S_BOOT` | `ZZLIGHT` mulai kolom 4 (sebelumnya kosong hasil clear) | `PROJECT` mulai kolom 4 | `setup()` lalu `delay(1000)` | B4A.2 |
| `S_CONNECTING` | `Connecting...   ` | kosong (16 spasi hasil clear; baris ini tidak dicetak) | selama polling di `connectWiFi()` | B4A.2 |
| `S_WIFI_ERR` | `WiFi Not Set!   ` | `Switching AP... ` | hold 2000 ms lalu `startAP()` | B4A.3 |
| `S_AP_MODE` | `ARTNET-DMX      ` + animasi `)` | `192.168.4.1     ` atau `Device Connect! ` | `startAP()`; isi baris 1 mengikuti `connectedDevices` | B4A.1, B4A.5 |
| `S_RUN` | `ARTNET-DMX      ` + animasi `>` | IP STA terpad 16 karakter | `connectWiFi()`, auto-heal, atau pulih dari disconnect | B4A.1 |
| `S_WIFI_DISCONN1` | `WiFi Disconnect!` | `Reconnecting... ` | putus kurang dari 30 detik; tanpa animasi | B4A.7 |
| `S_WIFI_DISCONN2` | `WiFi Disconnect!` | `Fallback to AP..` | hold 2000 ms sesudah 30 detik lalu `startAP()` | B4A.8 |
| `S_WIFI_FAIL` | `WiFi Failed!    ` | `Starting AP Mode` | hold 2500 ms lalu `startAP()` | B4A.4 |
| `S_WIFI_RST` | `WiFi Reset!     ` | `Rebooting...    ` | handler `/reset` menahan `delay(1500)` | B4A.6 |
| `S_MOD_CONN1` | `Module Connect! ` | `Rebooting...    ` | handler `/connect` menahan `delay(1500)` | B4A.6 |

Frame tertahan v4 (semua `case` di `changeScreen()` baris 574-659; setiap panggilan diawali `lcd.clear()` baris 578):

| State v4 | Baris 0 | Baris 1 | `delay` di dalam `changeScreen` | Simulasi |
|---|---|---|---|---|
| `S_BOOT` | ketik `ZZLIGHT` per huruf mulai kolom 5 | ketik `PROJECT` per huruf mulai kolom 5 | 150 ms per huruf + 900 ms | B4A.2 (14 frame perantara) |
| `S_CONNECTING` | `Connecting...   ` | 16 spasi dicetak eksplisit | 3000 ms | B4A.2 |
| `S_WIFI_ERR` | `WiFi Not Connect` | `Connecting...   ` | 3000 ms | B4A.3 |
| `S_AP_MODE` | `ARTNET-DMX      ` + animasi `)` | `192.168.4.1     ` | 0 | B4A.1 |
| `S_DEV_CONN` | `Device Connect! ` | `Loading...      ` | 3000 ms | B4A.5 |
| `S_MOD_CONN1` | `Module Connect! ` | `Rebooting...    ` | 3000 ms | B4A.6 |
| `S_MOD_CONN2` | `Module Connect! ` | `Loading...      ` | 3000 ms | B4A.2, B4A.7 |
| `S_RUN` | `ARTNET-DMX      ` + animasi `>` | IP STA terpad 16 karakter | 0 | B4A.1 |
| `S_WIFI_RST` | `WiFi Reset!     ` | `Rebooting...    ` | 3000 ms | B4A.6 |
| `S_WIFI_DISCONN1` | `WiFi Disconnect!` ditimpa animasi `>` karena `currentState` sengaja tetap `S_RUN` (guard baris 575) | `Reconnecting... ` | 0 | B4A.7 (6 frame overlay) |
| `S_WIFI_DISCONN2` | `WiFi Disconnect!` | `Rebooting...    ` | 3000 ms | B4A.8 |
| `S_WIFI_FAIL` | `WiFi Failed!    ` | `Wrong Password..` | 3000 ms | B4A.4 |

Matriks kombinasi animasi (animasi hanya menggambar bila state beranda aktif; v4 `S_WIFI_DISCONN1` adalah pengecualian karena state tetap RUN):

- RUN + baris 1 IP STA, step 0-5: B4A.1.
- AP + baris 1 `192.168.4.1`, step 0-5: B4A.1.
- AP + baris 1 `Device Connect!`, step 0-5: B4A.5.
- Disconnect v4 di atas teks `WiFi Disconnect!`, step 0-5: B4A.7.

Frame transien, parsial, dan beku:

- Frame kosong sesaat: setiap transisi diawali `lcd.clear()` (v5 baris 957, v4 baris 578, plus clear di `setup()`), sehingga layar berkedip kosong di dalam panggilan yang sama sebelum baris baru dicetak. Ini transien sinkron, bukan state tertahan; frame kosongnya ditunjukkan pada titik awal B4A.2.
- Sebelum `lcd.init()` pada daya/reset yang baru masuk, isi LCD belum ditentukan source. Frame kosong pada awal B4A.2 adalah titik sesudah clear, bukan klaim isi fisik sebelum inisialisasi.
- Tulis parsial hanya ada dua: animasi menulis kolom 10-15 baris 0 saja, dan pemantau stasiun v5 menulis baris 1 saja saat jumlah stasiun berubah.
- Frame terakhir membeku selama penundaan blocking: di v4 seluruh `delay` di dalam `changeScreen` dan polling asosiasi; di v5 `delay(1500)` handler `/connect` dan `/reset`, `delay(500)` handler `/reboot` (tanpa perubahan layar), polling asosiasi pada frame `Connecting...`, dan scan WiFi sinkron di mode AP. Sesudah jeda itu restart atau transisi berikutnya menggambar frame penuh.
- Kabel LCD/bus I2C putus: tidak ada frame deterministik yang dapat dijanjikan source (B4A.9); frame contoh di sana berlabel ilustrasi, bukan frame source.

Dengan dua tabel state, matriks animasi, dan poin transien di atas, seluruh literal yang dicetak ke LCD terhitung: v5 mencetak `ZZLIGHT`, `PROJECT`, `Connecting...`, `WiFi Not Set!`, `Switching AP...`, `ARTNET-DMX`, `Device Connect!`, `192.168.4.1`, IP STA dinamis, `WiFi Disconnect!`, `Reconnecting...`, `Fallback to AP..`, `WiFi Failed!`, `Starting AP Mode`, `WiFi Reset!`, `Rebooting...`, `Module Connect!`, spasi pengosong, dan karakter animasi `>`/`)`; v4 mencetak daftar yang sama ditambah `WiFi Not Connect`, `Loading...`, `Wrong Password..`, huruf per huruf `ZZLIGHT`/`PROJECT` mulai kolom 5, dan baris 16 spasi eksplisit pada `S_CONNECTING`. Tidak ada frame tertahan lain di kedua source.

### B5. Daftar temuan koreksi LCD (urut prioritas)

1. **State machine WiFi hilang macet total di v5 (sudah diperbaiki pada audit 8 Des 2026; menunggu verifikasi fisik H02).** Penyebab dahulu: satu variabel `currentState` dipakai sekaligus sebagai mode jaringan dan state layar; masuk `S_WIFI_DISCONN1` mematikan cabang reconnect RUN dan membuat `S_WIFI_DISCONN2` (Fallback to AP) beserta auto-heal AP tak tercapai dari jalur RUN. Perbaikan yang diterapkan: cabang reconnect loop kini berjalan pada RUN, DISCONN1, dan DISCONN2 dengan guard transisi tunggal ke DISCONN2 sesudah 30 detik, ingestion mencakup ketiga state tersebut, dan percobaan ulang dibatasi per 3 detik selama DISCONN1. Model logic test T14 (laporan audit 8 Des 2026) memvalidasi gerbang lama macet dan gerbang baru mencapai fallback lalu RUN. Verifikasi fisik yang masih wajib: cabut router 60 detik saat RUN pada hardware terflash ulang, amati transisi DISCONN1 lalu Fallback to AP lalu auto-heal RUN.
2. **State mati di v5 dibersihkan (sudah diterapkan pada audit 8 Des 2026).** Dahulu `S_WIFI_ERR` tidak tercapai dari jalur mana pun, `S_DEV_CONN` tanpa `case` (akan blank bila disetel), dan `S_MOD_CONN2` tak tercapai dengan teks gabungan salah makna. Kini `S_DEV_CONN` dan `S_MOD_CONN2` dihapus dari enum, `S_WIFI_ERR` benar-benar tampil selama 2 detik pada boot tanpa kredensial, dan cabang pending CONNECTING yang mati di `handleLCDAnimation()` dihapus.
3. **Layar perpisahan terlalu singkat di v5 (sudah diperbaiki menjadi 1,5 detik pada audit 8 Des 2026).** Dahulu simpan kredensial dan reset menampilkan pesan hanya 0,5 detik sebelum restart, melawan 3 detik di v4. Kini kedua handler menahan 1500 ms. Restart dari loop sesudah hold selesai tetap tercatat sebagai penyempurnaan opsional; jeda blocking 1,5 detik sebelum restart diterima karena respons HTTP sudah terkirim dan task DMX terus berjalan.
4. **Polling asosiasi tetap memblokir di kedua versi.** `connectWiFi()` adalah `while` blocking (v4 maks 10 detik langkah 500 ms; v5 maks 8 detik langkah 100 ms). Selama itu LCD beku di `Connecting...`, web server mati, dan tidak ada paket yang dibaca. `setup()` tetap memanggil `connectWiFi()` langsung (cabang pending CONNECTING yang sebelumnya tidak tercapai sudah dihapus pada audit). Koreksi lanjutan: jadikan asosiasi sebagai state loop agar layar dan server tetap hidup; ini perubahan lebih besar dari tiga temuan di atas.
5. **Penggambaran ulang penuh setiap transisi (kedua versi).** Setiap ganti state diawali `lcd.clear()`, sehingga layar berkedip sesaat. v5 sudah membuktikan pola tulis parsial pada baris AP (perubahan jumlah stasiun hanya menulis baris 1). Koreksi kosmetik: tulis hanya baris yang berubah untuk transisi berurutan yang berbagi judul, mulai dari pasangan DISCONN1 ke DISCONN2.
6. **Animasi menimpa teks disconnect adalah cacat v4 yang sudah hilang di v5, jangan dihidupkan lagi.** Pada v4, karena mode tetap RUN, gelombang `>` menimpa kolom 10-15 teks `WiFi Disconnect!` tiap 500 ms. Perbaikan temuan nomor 1 yang sudah diterapkan menjaga keuntungan ini: logika reconnect berjalan pada state disconnect, tetapi animasi tetap hanya menggambar pada state beranda RUN/AP sejati, bukan pada overlay disconnect.

### B6. Rekomendasi urutan koreksi LCD untuk sesi berikutnya

1. Perbaiki pemisahan mode vs layar (temuan 1): sudah diterapkan pada source pasca-audit dengan memasukkan state disconnect ke cabang reconnect loop. Yang tersisa adalah uji fisik skenario router dicabut 60 detik (H02 pada Lampiran 2 di COMPARE-A.md).
2. Bersihkan state mati dan putuskan nasib layar `WiFi Not Set!` (temuan 2): sudah diterapkan. Dua state dihapus, satu state dihidupkan pada boot tanpa kredensial.
3. Panjangkan layar simpan/reset (temuan 3): sudah diterapkan menjadi 1500 ms blocking di handler. Versi non-blocking tetap opsional.
4. Opsional: asosiasi non-blocking (temuan 4) dan redraw parsial (temuan 5), keduanya kosmetik dibanding temuan 1.

Rekomendasi 1 sampai 3 sudah diterapkan pada source v5 pasca-audit dan dicatat di `firmware/CHANGELOG.md`; dokumen ini diperbarui untuk mencerminkan keadaan tersebut. Yang tersisa adalah verifikasi fisik pemilik dan penyempurnaan opsional nomor 4.

## Kesimpulan LCD

Di sisi LCD, v5 pasca-audit adalah model yang benar: tidak ada lagi delay 3 detik di tengah loop, tidak ada lagi layar beku 6 detik saat pulih, dan boot jauh lebih cepat daripada urutan v4. Perbaikan trap state machine WiFi hilang menunggu verifikasi fisik H02 sesudah flash ulang pemilik (Lampiran 2 di `COMPARE-A.md`). Engine dibahas di `COMPARE-A.md`; screenshot tampilan web di `COMPARE-C.md`.


## Lampiran B: Checklist fisik terkait LCD (H02, H03, H05, H06, H10)

Baris berikut adalah bagian terkait LCD dari Lampiran 2 di `COMPARE-A.md` (checklist fisik H01-H10 lengkap ada di sana). Status: belum dijalankan agent; wajib dijalankan pemilik sesudah flash ulang.

| ID | Skenario fisik | Keadaan yang diharapkan |
|---|---|---|
| H02 | Cabut router saat RUN selama 60 detik, lalu sambungkan lagi | Layar `WiFi Disconnect!`/`Reconnecting...`; sesudah 30 detik `Fallback to AP..` 2 detik lalu beranda AP; router kembali lalu auto-heal ke RUN tanpa menyentuh modul. Kegagalan pada langkah ini berarti perbaikan T14 belum terverifikasi fisik |
| H03 | Cabut router 5 detik saat RUN | Layar disconnect sebentar, lalu langsung RUN saat router kembali |
| H05 | Boot pertama tanpa kredensial (sesudah reset) | BOOT, `WiFi Not Set!`/`Switching AP...` 2 detik, lalu AP `192.168.4.1` |
| H06 | HP bergabung dan terputus dari AP | Baris kedua LCD AP (baris 1 pada kode) berganti `Device Connect!` lalu kembali ke IP, tanpa pembekuan |
| H10 | Opsional bench: lepas kabel LCD saat RUN | Output DMX tetap jalan; LCD dapat membeku/garbled; sambung kembali kabel, layar pulih pada transisi state berikutnya |
