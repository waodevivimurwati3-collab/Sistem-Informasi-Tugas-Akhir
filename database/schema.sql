-- =========================================================
-- SKEMA DATABASE: SISTEM INFORMASI TUGAS AKHIR
-- =========================================================
CREATE DATABASE IF NOT EXISTS sistem_ta CHARACTER SET utf8mb4;
USE sistem_ta;

-- ---------------------------------------------------------
-- 1. USERS (akun login untuk semua role)
-- ---------------------------------------------------------
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    email VARCHAR(100) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,          -- disimpan hash (werkzeug/bcrypt)
    role ENUM('mahasiswa','dosen','admin') NOT NULL,
    is_active TINYINT(1) DEFAULT 1,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- ---------------------------------------------------------
-- 2. PRODI
-- ---------------------------------------------------------
CREATE TABLE prodi (
    id INT AUTO_INCREMENT PRIMARY KEY,
    kode_prodi VARCHAR(20) NOT NULL UNIQUE,
    nama_prodi VARCHAR(100) NOT NULL,
    jenjang VARCHAR(10) NOT NULL DEFAULT 'S1'
);

-- ---------------------------------------------------------
-- 3. DOSEN
-- ---------------------------------------------------------
CREATE TABLE dosen (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    nidn VARCHAR(20) NOT NULL UNIQUE,
    nama_lengkap VARCHAR(100) NOT NULL,
    prodi_id INT,
    no_hp VARCHAR(20),
    jabatan_fungsional VARCHAR(50),
    foto VARCHAR(255),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (prodi_id) REFERENCES prodi(id) ON DELETE SET NULL
);

-- ---------------------------------------------------------
-- 4. MAHASISWA
-- ---------------------------------------------------------
CREATE TABLE mahasiswa (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    nim VARCHAR(20) NOT NULL UNIQUE,
    nama_lengkap VARCHAR(100) NOT NULL,
    prodi_id INT,
    semester INT DEFAULT 1,
    no_hp VARCHAR(20),
    dosen_pembimbing_id INT NULL,
    foto VARCHAR(255),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (prodi_id) REFERENCES prodi(id) ON DELETE SET NULL,
    FOREIGN KEY (dosen_pembimbing_id) REFERENCES dosen(id) ON DELETE SET NULL
);

-- ---------------------------------------------------------
-- 5. PENGAJUAN JUDUL
-- ---------------------------------------------------------
CREATE TABLE pengajuan_judul (
    id INT AUTO_INCREMENT PRIMARY KEY,
    mahasiswa_id INT NOT NULL,
    judul VARCHAR(255) NOT NULL,
    deskripsi TEXT,
    dosen_id INT NULL,                        -- calon pembimbing yang dituju
    status ENUM('diajukan','disetujui','ditolak') DEFAULT 'diajukan',
    catatan_dosen TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (mahasiswa_id) REFERENCES mahasiswa(id) ON DELETE CASCADE,
    FOREIGN KEY (dosen_id) REFERENCES dosen(id) ON DELETE SET NULL
);

-- ---------------------------------------------------------
-- 6. PROPOSAL (upload dokumen proposal)
-- ---------------------------------------------------------
CREATE TABLE proposal (
    id INT AUTO_INCREMENT PRIMARY KEY,
    pengajuan_judul_id INT NOT NULL,
    mahasiswa_id INT NOT NULL,
    file_path VARCHAR(255) NOT NULL,
    versi INT DEFAULT 1,
    status ENUM('menunggu','diterima','revisi') DEFAULT 'menunggu',
    uploaded_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (pengajuan_judul_id) REFERENCES pengajuan_judul(id) ON DELETE CASCADE,
    FOREIGN KEY (mahasiswa_id) REFERENCES mahasiswa(id) ON DELETE CASCADE
);

-- ---------------------------------------------------------
-- 7. REVISI
-- ---------------------------------------------------------
CREATE TABLE revisi (
    id INT AUTO_INCREMENT PRIMARY KEY,
    proposal_id INT NOT NULL,
    dosen_id INT NOT NULL,
    catatan_revisi TEXT NOT NULL,
    file_revisi VARCHAR(255),
    status ENUM('menunggu_perbaikan','selesai') DEFAULT 'menunggu_perbaikan',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (proposal_id) REFERENCES proposal(id) ON DELETE CASCADE,
    FOREIGN KEY (dosen_id) REFERENCES dosen(id) ON DELETE CASCADE
);

-- ---------------------------------------------------------
-- 8. JADWAL (jadwal bimbingan / seminar / sidang)
-- ---------------------------------------------------------
CREATE TABLE jadwal (
    id INT AUTO_INCREMENT PRIMARY KEY,
    mahasiswa_id INT NOT NULL,
    jenis ENUM('bimbingan','seminar_proposal','sidang_akhir') NOT NULL,
    tanggal DATE NOT NULL,
    waktu TIME NOT NULL,
    ruangan VARCHAR(50),
    keterangan VARCHAR(255),
    status ENUM('terjadwal','selesai','batal') DEFAULT 'terjadwal',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (mahasiswa_id) REFERENCES mahasiswa(id) ON DELETE CASCADE
);

-- ---------------------------------------------------------
-- 9. PENGUJI (relasi many-to-many jadwal <-> dosen penguji)
-- ---------------------------------------------------------
CREATE TABLE jadwal_penguji (
    id INT AUTO_INCREMENT PRIMARY KEY,
    jadwal_id INT NOT NULL,
    dosen_id INT NOT NULL,
    peran ENUM('ketua','penguji_1','penguji_2','pembimbing') DEFAULT 'penguji_1',
    FOREIGN KEY (jadwal_id) REFERENCES jadwal(id) ON DELETE CASCADE,
    FOREIGN KEY (dosen_id) REFERENCES dosen(id) ON DELETE CASCADE
);

-- ---------------------------------------------------------
-- 10. SEMINAR (hasil seminar proposal)
-- ---------------------------------------------------------
CREATE TABLE seminar (
    id INT AUTO_INCREMENT PRIMARY KEY,
    jadwal_id INT NOT NULL,
    mahasiswa_id INT NOT NULL,
    nilai DECIMAL(5,2),
    catatan TEXT,
    status ENUM('lulus','tidak_lulus','mengulang') DEFAULT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (jadwal_id) REFERENCES jadwal(id) ON DELETE CASCADE,
    FOREIGN KEY (mahasiswa_id) REFERENCES mahasiswa(id) ON DELETE CASCADE
);

-- ---------------------------------------------------------
-- 11. SIDANG (hasil sidang akhir/skripsi)
-- ---------------------------------------------------------
CREATE TABLE sidang (
    id INT AUTO_INCREMENT PRIMARY KEY,
    jadwal_id INT NOT NULL,
    mahasiswa_id INT NOT NULL,
    nilai DECIMAL(5,2),
    catatan TEXT,
    status_kelulusan ENUM('lulus','lulus_revisi','tidak_lulus') DEFAULT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (jadwal_id) REFERENCES jadwal(id) ON DELETE CASCADE,
    FOREIGN KEY (mahasiswa_id) REFERENCES mahasiswa(id) ON DELETE CASCADE
);

-- ---------------------------------------------------------
-- 12. PENGATURAN (setting umum aplikasi, key-value)
-- ---------------------------------------------------------
CREATE TABLE pengaturan (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nama_aplikasi VARCHAR(100) DEFAULT 'Sistem Informasi Tugas Akhir',
    tahun_akademik VARCHAR(20),
    email_kontak VARCHAR(100),
    no_kontak VARCHAR(20),
    alamat TEXT,
    logo VARCHAR(255)
);

-- ---------------------------------------------------------
-- DATA AWAL (SEED)
-- ---------------------------------------------------------
INSERT INTO prodi (kode_prodi, nama_prodi, jenjang) VALUES
('TI', 'Teknik Informatika', 'S1'),
('SI', 'Sistem Informasi', 'S1');

INSERT INTO pengaturan (nama_aplikasi, tahun_akademik, email_kontak, no_kontak)
VALUES ('Sistem Informasi Tugas Akhir', '2025/2026', 'admin@kampus.ac.id', '08123456789');

-- CATATAN: akun contoh (admin, dosen1, mhs1) TIDAK di-insert di sini karena
-- password harus di-hash oleh aplikasi (werkzeug). Setelah schema ini
-- diimport, jalankan "python seed.py" dari root project untuk membuat
-- akun contoh secara otomatis dengan password yang sudah benar.
