# Sistem Penitipan Hewan

Aplikasi web lokal untuk mengelola penitipan berbagai jenis hewan menggunakan Flask dan MySQL.

## Fitur
- Halaman beranda dan formulir pemesanan.
- Login administrator.
- Dashboard ringkasan pelanggan, hewan, pemesanan, penitipan, kandang, dan pendapatan.
- CRUD enam tabel: pelanggan, hewan, pemesanan, kandang, penitipan, pembayaran.
- Konfirmasi pemesanan.
- Pencarian dan tampilan data per tabel.
- Validasi relasi foreign key melalui MySQL.

## Struktur folder
```text
penitipan_hewan_web/
├── app.py
├── config.py
├── db.py
├── schema.sql
├── requirements.txt
├── .env.example
├── README.md
├── static/css/style.css
└── templates/
```

## Instalasi di Windows (XAMPP + Anaconda/VS Code)
1. Jalankan MySQL dari XAMPP.
2. Buka phpMyAdmin, pilih Import, lalu impor `schema.sql`.
3. Buka folder proyek di VS Code.
4. Buat environment (opsional):
   ```powershell
   conda create -n penitipan python=3.11
   conda activate penitipan
   ```
5. Instal dependensi:
   ```powershell
   pip install -r requirements.txt
   ```
6. Salin `.env.example` menjadi `.env`, lalu sesuaikan konfigurasi database.
7. Jalankan:
   ```powershell
   python app.py
   ```
8. Buka `http://127.0.0.1:5000`.

## Login admin demo
- Username: `admin`
- Password: `admin123`

Ganti username/password dan `SECRET_KEY` pada `.env` sebelum aplikasi dipakai di luar komputer lokal.

## Catatan
Database tetap menggunakan enam tabel sesuai ERD. Akun admin demo disimpan pada konfigurasi aplikasi, bukan tabel ketujuh, agar struktur basis data tetap enam tabel.
