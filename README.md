# Sistem Informasi Tugas Akhir (SI-TA)

Aplikasi web untuk mengelola alur tugas akhir/skripsi mahasiswa: pengajuan judul,
upload proposal, revisi, jadwal seminar & sidang — dengan 3 role: **Mahasiswa**,
**Dosen**, dan **Admin**.

**Stack:** Flask (Python) + MySQL + Bootstrap 5

## Struktur Folder

```
sistem_ta/
├── app.py                  # Entry point aplikasi
├── config.py                # Konfigurasi (DB, secret key, upload)
├── models.py                 # Model SQLAlchemy (semua tabel)
├── seed.py                  # Script buat akun contoh (admin/dosen/mahasiswa)
├── requirements.txt
├── database/
│   └── schema.sql            # Skema database MySQL lengkap
├── routes/
│   ├── auth.py                # Login, register, logout
│   ├── mahasiswa.py           # Semua route menu Mahasiswa
│   ├── dosen.py               # Semua route menu Dosen
│   ├── admin.py               # Semua route menu Admin
│   └── decorators.py          # @role_required untuk proteksi akses
├── templates/
│   ├── layout/                # base_public.html & base_dashboard.html (sidebar)
│   ├── public/                # home, tentang, kontak
│   ├── auth/                  # login, register
│   ├── mahasiswa/             # dashboard, ajukan_judul, upload_proposal, status, revisi, jadwal, profil
│   ├── dosen/                 # dashboard, daftar_mahasiswa, persetujuan_judul, revisi, seminar, sidang
│   ├── admin/                 # dashboard, data_mahasiswa, data_dosen, data_prodi, pengajuan, penjadwalan, laporan, pengaturan
│   └── errors/                # 403, 404
└── static/
    ├── css/style.css
    └── uploads/                # tempat file proposal/revisi disimpan
```

## Instalasi

### 1. Buat virtual environment & install dependency
```bash
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac/Linux

pip install -r requirements.txt
```

### 2. Buat database MySQL
Buka MySQL (phpMyAdmin/CLI), lalu jalankan isi file `database/schema.sql`.
Ini akan membuat database `sistem_ta` beserta semua tabelnya.

```bash
mysql -u root -p < database/schema.sql
```

### 3. Atur koneksi database
Edit `config.py` atau set environment variable sesuai kredensial MySQL kamu:
```
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=passwordmu
DB_NAME=sistem_ta
```

### 4. Buat akun contoh (admin, dosen, mahasiswa)
```bash
python seed.py
```
Setelah ini kamu bisa login dengan:

| Role      | Username | Password  |
|-----------|----------|-----------|
| Admin     | admin    | admin123  |
| Dosen     | dosen1   | dosen123  |
| Mahasiswa | mhs1     | mhs123    |

### 5. Jalankan aplikasi
```bash
python app.py
```
Buka browser ke `http://127.0.0.1:5000`

## Alur Penggunaan Singkat

1. **Mahasiswa** login → ajukan judul → tunggu persetujuan dosen → upload proposal → terima revisi → cek jadwal seminar/sidang.
2. **Dosen** login → setujui/tolak judul mahasiswa bimbingan → beri catatan revisi → input nilai seminar & sidang.
3. **Admin** login → kelola data mahasiswa/dosen/prodi → pantau semua pengajuan → buat jadwal seminar/sidang → lihat laporan rekap → atur pengaturan aplikasi.

## Yang Masih Perlu Dikembangkan (opsional, sesuai kebutuhan kamu)

- Fitur tambah/edit data Mahasiswa & Dosen oleh Admin (saat ini baru lihat + hapus; NIM/NIDN dibuat lewat registrasi/seed).
- Notifikasi email saat status pengajuan/revisi berubah.
- Export laporan ke PDF/Excel.
- Riwayat versi proposal & preview file langsung di browser.
- Validasi form lebih ketat + pesan error per-field.
