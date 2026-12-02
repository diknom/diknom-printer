# DikNom Printer

Panel printer untuk Linux berbasis CUPS: memantau printer yang terhubung, antrean cetak,
jumlah lembar yang sudah keluar, dan mengatur urutan halaman (depan/belakang).

Dibuat untuk Epson L360 di Ubuntu, tetapi bagian pemantauan (status, antrean, hitungan
lembar, urutan cetak) berlaku untuk printer CUPS apa pun.

![Dashboard](img/01-dashboard.png)

## Fitur

- **Dashboard** — printer terhubung atau tidak, model, port USB, driver, status antrean,
  job aktif, dan jumlah lembar yang keluar hari ini.
- **Antrean** — job yang sedang/akan dicetak, tombol Segarkan, Perbaiki antrean
  (reset USB + lepas pause), dan Batalkan semua job.
- **Riwayat** — daftar job CUPS (hari ini / semua) beserta jumlah lembar tiap job.
- **Pengaturan** — urutan cetak: **Depan → Belakang** atau **Belakang → Depan**.
- **Alat** — diagnostik USB/CUPS, cek status kertas lewat USB, buka panel CUPS,
  buka folder log.
- **CLI** — `diknom-printer --cli`, `cekcetak`, `cetakfix`.
- Tidak mencetak apa pun secara otomatis. Aksi yang butuh root memakai `pkexec`
  (dialog izin di desktop).

![Antrean](img/02-antrean.png)
![Riwayat](img/03-riwayat.png)
![Pengaturan](img/04-pengaturan.png)
![Alat](img/05-alat.png)

## Persyaratan

- Linux dengan CUPS (uji di Ubuntu 26.10).
- `python3`, `python3-tk`, `python3-cups`.
- Untuk Epson L360: `printer-driver-gutenprint` (profil **Epson L310** — mesin cetak
  seri L310/L350/L355/L360 sama).

```bash
sudo apt install python3-tk python3-cups printer-driver-gutenprint
```

## Instalasi

```bash
git clone https://github.com/diknom/diknom-printer.git
cd diknom-printer
./install.sh
```

`install.sh` menyalin aplikasi ke `~/.local/share/diknom-printer`, membuat perintah
`diknom-printer`, `cekcetak`, `cetakfix` di `~/.local/bin`, dan memasang entri menu.

Pasang aturan udev agar printer selalu punya nama perangkat tetap
(`/dev/epson-l360`) walau dicabut/colok atau setelah reboot:

```bash
sudo cp udev/99-epson-l360.rules /etc/udev/rules.d/
sudo udevadm control --reload-rules
sudo udevadm trigger --subsystem-match=usbmisc
```

## Membuat antrean printer (Epson L360)

```bash
lpadmin -p EPSON-L360 -E \
  -v "parallel:/dev/epson-l360" \
  -m "gutenprint.5.3://escp2-l310/expert"
lpadmin -d EPSON-L360
```

Kenapa `parallel:/dev/...` dan bukan `usb://...`? Backend `usb` (libusb) sering
mengalami `USB pipe stalled` pada printer ini; job lalu diulang dari halaman 1
(terlihat seperti loop dan menghabiskan kertas). Jalur kernel `usblp` lebih stabil.

## Pemakaian

```bash
diknom-printer          # GUI
diknom-printer --cli    # ringkasan cepat
cekcetak                # hitungan lembar hari ini
cekcetak semua          # semua job yang masih disimpan CUPS
cetakfix                # pulihkan antrean yang macet/paused
```

Pintasan GUI: `Ctrl+1` … `Ctrl+6` untuk pindah halaman.

## Cara kerja hitungan lembar

- Angka "Lembar keluar" diambil dari `/var/log/cups/page_log` (catatan permanen CUPS).
  Aktifkan dengan menambahkan di `/etc/cups/cupsd.conf`:
  `PageLogFormat "%p %u %j %T %P %C"` (baris `PageLogFormat` kosong diabaikan CUPS).
- Daftar job diambil lewat IPP (`pycups`). CUPS 2.4 tidak mengirim `job-name` /
  `job-originating-user-name` lewat `getJobAttributes`, jadi nama user diambil dari
  `lpstat -W all -o`.
- Untuk job yang masih berjalan, kolom progres memakai `printer-state-message`
  (mis. "Processing page 3" → "menyiapkan halaman 3").

## Urutan cetak

Gutenprint defaultnya `Reverse` (halaman terakhir keluar lebih dulu). Ubah lewat
halaman **Pengaturan** di aplikasi, atau:

```bash
lpadmin -p EPSON-L360 -o OutputOrder=Normal    # depan → belakang
lpadmin -p EPSON-L360 -o OutputOrder=Reverse   # belakang → depan
lpoptions -p EPSON-L360 -l | grep -i outputorder
```

## Struktur repo

```
app/diknom-printer        aplikasi GUI + mode CLI (Tkinter)
tools/cekcetak            hitung lembar/job lewat CLI
tools/cetakfix            pembungkus sudo untuk cetakfix-root
tools/cetakfix-root       reset antrean + enumerasi USB
tools/setorder.sh         ubah urutan cetak (dipanggil GUI via pkexec)
tools/portstatus.py       baca status kertas/error printer via USB
udev/99-epson-l360.rules  symlink /dev/epson-l360 yang stabil
install.sh                pemasang untuk pengguna
```

## Kontribusi

Issue dan pull request terbuka. Kalau menambah dukungan printer lain, sebaiknya
jadikan nama antrean dan perangkat sebagai konfigurasi (sekarang masih `EPSON-L360`
dan `/dev/epson-l360`).

## Lisensi

MIT — lihat [LICENSE](LICENSE).
