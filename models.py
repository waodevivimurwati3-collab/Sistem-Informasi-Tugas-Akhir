from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

db = SQLAlchemy()


class User(db.Model, UserMixin):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.Enum("mahasiswa", "dosen", "admin"), nullable=False)
    is_active_flag = db.Column("is_active", db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password):
        self.password = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password, password)


class Prodi(db.Model):
    __tablename__ = "prodi"
    id = db.Column(db.Integer, primary_key=True)
    kode_prodi = db.Column(db.String(20), unique=True, nullable=False)
    nama_prodi = db.Column(db.String(100), nullable=False)
    jenjang = db.Column(db.String(10), default="S1")


class Dosen(db.Model):
    __tablename__ = "dosen"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    nidn = db.Column(db.String(20), unique=True, nullable=False)
    nama_lengkap = db.Column(db.String(100), nullable=False)
    prodi_id = db.Column(db.Integer, db.ForeignKey("prodi.id"))
    no_hp = db.Column(db.String(20))
    jabatan_fungsional = db.Column(db.String(50))
    foto = db.Column(db.String(255))

    user = db.relationship("User", backref="dosen_profile")
    prodi = db.relationship("Prodi")


class Mahasiswa(db.Model):
    __tablename__ = "mahasiswa"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    nim = db.Column(db.String(20), unique=True, nullable=False)
    nama_lengkap = db.Column(db.String(100), nullable=False)
    prodi_id = db.Column(db.Integer, db.ForeignKey("prodi.id"))
    semester = db.Column(db.Integer, default=1)
    no_hp = db.Column(db.String(20))
    dosen_pembimbing_id = db.Column(db.Integer, db.ForeignKey("dosen.id"), nullable=True)
    foto = db.Column(db.String(255))

    user = db.relationship("User", backref="mahasiswa_profile")
    prodi = db.relationship("Prodi")
    dosen_pembimbing = db.relationship("Dosen")


class PengajuanJudul(db.Model):
    __tablename__ = "pengajuan_judul"
    id = db.Column(db.Integer, primary_key=True)
    mahasiswa_id = db.Column(db.Integer, db.ForeignKey("mahasiswa.id"), nullable=False)
    judul = db.Column(db.String(255), nullable=False)
    deskripsi = db.Column(db.Text)
    dosen_id = db.Column(db.Integer, db.ForeignKey("dosen.id"), nullable=True)
    status = db.Column(db.Enum("diajukan", "disetujui", "ditolak"), default="diajukan")
    catatan_dosen = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    mahasiswa = db.relationship("Mahasiswa", backref="pengajuan_list")
    dosen = db.relationship("Dosen")


class Proposal(db.Model):
    __tablename__ = "proposal"
    id = db.Column(db.Integer, primary_key=True)
    pengajuan_judul_id = db.Column(db.Integer, db.ForeignKey("pengajuan_judul.id"), nullable=False)
    mahasiswa_id = db.Column(db.Integer, db.ForeignKey("mahasiswa.id"), nullable=False)
    file_path = db.Column(db.String(255), nullable=False)
    versi = db.Column(db.Integer, default=1)
    status = db.Column(db.Enum("menunggu", "diterima", "revisi"), default="menunggu")
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)

    mahasiswa = db.relationship("Mahasiswa", backref="proposal_list")
    pengajuan = db.relationship("PengajuanJudul")


class Revisi(db.Model):
    __tablename__ = "revisi"
    id = db.Column(db.Integer, primary_key=True)
    proposal_id = db.Column(db.Integer, db.ForeignKey("proposal.id"), nullable=False)
    dosen_id = db.Column(db.Integer, db.ForeignKey("dosen.id"), nullable=False)
    catatan_revisi = db.Column(db.Text, nullable=False)
    file_revisi = db.Column(db.String(255))
    status = db.Column(db.Enum("menunggu_perbaikan", "selesai"), default="menunggu_perbaikan")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    proposal = db.relationship("Proposal", backref="revisi_list")
    dosen = db.relationship("Dosen")


class Jadwal(db.Model):
    __tablename__ = "jadwal"
    id = db.Column(db.Integer, primary_key=True)
    mahasiswa_id = db.Column(db.Integer, db.ForeignKey("mahasiswa.id"), nullable=False)
    jenis = db.Column(db.Enum("bimbingan", "seminar_proposal", "sidang_akhir"), nullable=False)
    tanggal = db.Column(db.Date, nullable=False)
    waktu = db.Column(db.Time, nullable=False)
    ruangan = db.Column(db.String(50))
    keterangan = db.Column(db.String(255))
    status = db.Column(db.Enum("terjadwal", "selesai", "batal"), default="terjadwal")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    mahasiswa = db.relationship("Mahasiswa", backref="jadwal_list")


class JadwalPenguji(db.Model):
    __tablename__ = "jadwal_penguji"
    id = db.Column(db.Integer, primary_key=True)
    jadwal_id = db.Column(db.Integer, db.ForeignKey("jadwal.id"), nullable=False)
    dosen_id = db.Column(db.Integer, db.ForeignKey("dosen.id"), nullable=False)
    peran = db.Column(db.Enum("ketua", "penguji_1", "penguji_2", "pembimbing"), default="penguji_1")

    jadwal = db.relationship("Jadwal", backref="penguji_list")
    dosen = db.relationship("Dosen")


class Seminar(db.Model):
    __tablename__ = "seminar"
    id = db.Column(db.Integer, primary_key=True)
    jadwal_id = db.Column(db.Integer, db.ForeignKey("jadwal.id"), nullable=False)
    mahasiswa_id = db.Column(db.Integer, db.ForeignKey("mahasiswa.id"), nullable=False)
    nilai = db.Column(db.Numeric(5, 2))
    catatan = db.Column(db.Text)
    status = db.Column(db.Enum("lulus", "tidak_lulus", "mengulang"), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Sidang(db.Model):
    __tablename__ = "sidang"
    id = db.Column(db.Integer, primary_key=True)
    jadwal_id = db.Column(db.Integer, db.ForeignKey("jadwal.id"), nullable=False)
    mahasiswa_id = db.Column(db.Integer, db.ForeignKey("mahasiswa.id"), nullable=False)
    nilai = db.Column(db.Numeric(5, 2))
    catatan = db.Column(db.Text)
    status_kelulusan = db.Column(db.Enum("lulus", "lulus_revisi", "tidak_lulus"), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Pengaturan(db.Model):
    __tablename__ = "pengaturan"
    id = db.Column(db.Integer, primary_key=True)
    nama_aplikasi = db.Column(db.String(100), default="Sistem Informasi Tugas Akhir")
    tahun_akademik = db.Column(db.String(20))
    email_kontak = db.Column(db.String(100))
    no_kontak = db.Column(db.String(20))
    alamat = db.Column(db.Text)
    logo = db.Column(db.String(255))
