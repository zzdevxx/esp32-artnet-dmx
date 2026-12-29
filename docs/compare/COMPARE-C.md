# COMPARE C | Tampilan Web v5 | ZZLIGHT ESP32 Art-Net DMX

Screenshot tampilan web v5 pada semua halaman dan state utamanya, dirender dari template produksi `artnet_dmx_v5.txt`. Perilaku endpoint serta perbedaan server v4 terhadap v5 dibahas di `COMPARE-A.md` subbab A6; tampilan LCD ada di `COMPARE-B.md`. Semua preview pada dokumen ini memakai viewport mobile.

- v4: `D:\ANDREAS\PERSONAL\esp32-artnet-dmx\firmware\artnet_dmx_v4.txt` | 23.560 byte | 680 baris | SHA-256 `283128639452DECE7FEDF94D5A694AFD2B7DAF02C4211E663C6B4CC5F3493612`
- v5: `D:\ANDREAS\PERSONAL\esp32-artnet-dmx\firmware\artnet_dmx_v5.txt` label revisi 5.3 | 41.303 byte | 1.045 baris | SHA-256 `4F04F4C0BDF738EF052C2692915F685E176FB6D8BE0CCFF0292B51A17DF98AD3` (pasca-audit keamanan 8 Des 2026)
- Ukuran compile diukur 8 Des 2026 dengan arduino-cli dan core ESP32 4.0.0, board `esp32doit-devkit-v1`, library `LiquidCrystal_I2C` 2.0.0 dari sketchbook. Semua klaim waktu layar di dokumen ini turunan konstanta `delay()`/timer di source, bukan pengukuran osiloskop.

**Amendemen pasca-audit 8 Des 2026:** dokumen ini sudah diperbarui ke source v5 pasca-audit (hash pada metadata di atas; laporan audit 8 Des 2026 semula terpisah di `TEST.md` root workspace, dihapus pemilik pada 10 Des 2026, dan checklist verifikasi fisiknya dipindahkan ke Lampiran 2 di COMPARE-A.md). Cabang reconnect kini tetap berjalan pada state layar disconnect sehingga jalur fallback AP dan auto-heal tercapai lagi; `S_DEV_CONN` dan `S_MOD_CONN2` dihapus; `S_WIFI_ERR` kini tampil pada boot tanpa kredensial. Bagian yang masih berlabel historis menandai perilaku source sebelum perbaikan audit secara eksplisit. Nomor baris source v5 pada dokumen ini diselaraskan ke berkas v5.3 saat ini (1.045 baris): `DMXCoreTask` baris 373-422 (konstanta periode baris 370), `loop` baris 465-612, `sendArtPollReply` baris 615-694, `registerWebRoutes` baris 783-948, `setScreenState` baris 951-1015, `handleLCDAnimation` baris 1017-1045. Hardening 5.3 menambah baris sebelum fungsi-fungsi akhir, sehingga anchor pra-5.3 bergeser hingga puluhan baris. Revisi 5.3 pada hari yang sama menambahkan hardening keamanan non-LCD (Origin guard endpoint mutasi, penghapusan CORS wildcard, throttle dan tujuan port sumber ArtPollReply, pemeriksaan tulis NVS, VersInfo 5.3) tanpa mengubah isi simulasi LCD pada dokumen ini (hanya menggeser nomor baris fungsi sesudah titik sisip); rinciannya di subbab Revisi 5.3 pada `firmware/CHANGELOG.md`. Pada 10 Des 2026 dokumen induk dipecah menjadi tiga berkas: COMPARE-A.md (file ini, engine), COMPARE-B.md (LCD), dan COMPARE-C.md (web); inventaris frame B4A.11 ada di COMPARE-B.md, preview web ada di COMPARE-C.md, dan Lampiran 2 checklist H01-H10 tetap di COMPARE-A.md.

## Tampilan web v5 (screenshot render template produksi)

Preview ini dibuat pada 10 Des 2026 dengan merender tiga template halaman yang diekstrak verbatim dari `artnet_dmx_v5.txt` hash metadata dokumen ini (pola ekstraksi yang sama dengan `tools/test_web_playwright_chrome.py` baris 27-30), disajikan oleh mock server lokal di PC, lalu dirender Chrome melalui Playwright. Ini bukan tangkapan dari ESP32 fisik karena board tidak terhubung pada sesi pembuatan dokumen; bytes HTML, CSS, dan JavaScript yang dirender identik dengan template firmware, sedangkan data `/scan` dan `/status` berupa payload mock berbentuk persis respons firmware. Di perangkat asli satu-satunya perbedaan adalah data jaringan aktual, jam browser klien pada halaman monitor, dan font/emoji sistem browser serta sistem operasi.

Identitas template yang dirender (hash SHA-256 12 heksadesimal pertama dari hasil ekstraksi):

| Template | Dilayani firmware pada | Ukuran hasil ekstraksi | SHA-256 (12 heks pertama) |
|---|---|---:|---|
| `AP_HTML` | `GET /`, `GET /setup` pada mode AP | 6.054 byte | `ef2414e340db` |
| `SAVED_HTML` | respons `POST /connect` sesudah kredensial disimpan | 1.302 byte | `0e6feca802be` |
| `RUN_HTML` | `GET /` mode RUN dan `GET /monitor` | 6.262 byte | `c1b31ae8dce6` |

Payload mock yang dipakai untuk semua screenshot di bagian ini:

| Endpoint | Skenario | Payload |
|---|---|---|
| `/scan` | populated | `ZZLIGHT-Stage` terkunci 92%, `FOH-Guest` terbuka 64%, `RT-RWNet_5G` terkunci 36% (field `ssid`, `sec`, `sig` persis handler firmware) |
| `/scan` | empty | `[]` sehingga JS menampilkan `No WiFi found` |
| `/scan` | failed | HTTP 500 dengan body non-JSON sehingga JS masuk cabang catch dan menampilkan `Scan failed` |
| `/scan` | scanning | respons populated ditunda 5 detik; screenshot diambil saat daftar masih menampilkan `Scanning WiFi networks...` |
| `/status` | RUN baik | ip `192.168.1.150`, wifi `ZZLIGHT-Stage`, status `Connected`, mode `RUN`, rssi -52, rx_count 24890, dmx `Active` |
| `/status` | RUN sedang | sama seperti RUN baik, rssi -70, dmx `No Signal` |
| `/status` | RUN lemah/loss | sama seperti RUN baik, rssi -90, dmx `Loss Signal` |
| `/status` | AP terhubung | ip `192.168.4.1`, wifi `ARTNET-DMX`, status `Connected`, mode `AP`, stations 1, rx_count 0, dmx `No Signal` |
| `/status` | AP tanpa perangkat | sama seperti AP terhubung, stations 0, status `No Device` |
| `/status` | loading | respons RUN baik ditunda 5 detik; screenshot diambil saat nilai masih `Loading...` |

Semua screenshot memakai viewport mobile 390x844 (deviceScaleFactor 2, tersentuh), mengikuti pola mobile pada suite Playwright proyek; preview desktop sengaja tidak disertakan agar pembaca tidak tercampur antara dua lebar tampilan. Semua screenshot adalah full-page. Screenshot memperlihatkan tampilan default; state CSS hover, focus-visible, active, dan disabled didefinisikan di template (dibahas pada A6 di `COMPARE-A.md`) dan tidak dibekukan sebagai gambar. Halaman saved diambil lewat submit form `/connect` yang sebenarnya ke mock server. File gambar disimpan sebagai PNG di `../compare-web/` dan ditautkan dari dokumen ini.

### 1. Halaman setup AP (`AP_HTML`)

Mobile, keadaan scanning (`/scan` ditunda):

![Setup AP mobile keadaan scanning](../compare-web/web-setup-mobile-scanning.png)

Mobile, daftar jaringan populated, form masih kosong, tombol toggle password `SHOW`:

![Setup AP mobile daftar jaringan populated](../compare-web/web-setup-mobile-list.png)

Mobile, SSID terisi dari klik daftar (`ZZLIGHT-Stage`), password terisi dan diperlihatkan lewat toggle sehingga tombol berubah menjadi `HIDE` dan isi password terlihat sebagai teks:

![Setup AP mobile password diperlihatkan](../compare-web/web-setup-mobile-password-shown.png)

Mobile, scan kosong menampilkan `No WiFi found`:

![Setup AP mobile tidak ada jaringan](../compare-web/web-setup-mobile-empty.png)

Mobile, scan gagal menampilkan `Scan failed` merah di dalam kotak daftar:

![Setup AP mobile scan gagal](../compare-web/web-setup-mobile-scan-failed.png)

### 2. Halaman saved (`SAVED_HTML`)

Mobile, sesudah submit `/connect`:

![Saved mobile sesudah submit connect](../compare-web/web-saved-mobile.png)

### 3. Halaman monitor (`RUN_HTML`)

Mobile, keadaan awal loading sebelum `/status` pertama kembali (tanggal dan jam sudah diisi JS dari waktu browser klien):

![Monitor mobile keadaan loading](../compare-web/web-monitor-mobile-loading.png)

Mobile, RUN baik: status `Connected` hijau, sinyal `-52 dBm (Good)` hijau, DMX `Active` hijau, kedua tombol tampil:

![Monitor mobile RUN baik](../compare-web/web-monitor-mobile-run-good.png)

Mobile, RUN sedang: rssi -70 menjadi `Medium` kuning dan DMX `No Signal` kuning:

![Monitor mobile RUN sedang](../compare-web/web-monitor-mobile-run-medium.png)

Mobile, RUN lemah/loss: rssi -90 menjadi `Weak` merah dan DMX `Loss Signal` merah:

![Monitor mobile RUN lemah loss](../compare-web/web-monitor-mobile-run-weak-loss.png)

Mobile, mode AP dengan satu stasiun: sinyal menjadi `Direct Mode` dan tombol `WiFi Reset` disembunyikan JS:

![Monitor mobile AP terhubung](../compare-web/web-monitor-mobile-ap-connected.png)

Mobile, mode AP tanpa stasiun: status `No Device` merah, sinyal `Direct Mode`, tombol `WiFi Reset` tetap disembunyikan:

![Monitor mobile AP tanpa perangkat](../compare-web/web-monitor-mobile-ap-nodevice.png)

## Lampiran C: Checklist fisik terkait web (H04, H08)

Baris berikut adalah bagian terkait web dari Lampiran 2 di `COMPARE-A.md` (checklist fisik H01-H10 lengkap ada di sana). Status: belum dijalankan agent; wajib dijalankan pemilik sesudah flash ulang.

| ID | Skenario fisik | Keadaan yang diharapkan |
|---|---|---|
| H04 | Boot dengan password salah, lalu betulkan dari portal | Failed 2,5 detik, AP muncul, simpan kredensial baru, restart, lalu RUN |
| H08 | Reset dari web saat DMX aktif, lalu saat idle | Aktif: HTTP 409 dan modul tetap jalan. Idle: layar reset tampil sekitar 1,5 detik lalu restart ke AP |
