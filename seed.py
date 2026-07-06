"""
Jalankan skrip ini SEKALI setelah database & tabel dibuat (import schema.sql)
untuk membuat akun contoh dengan password ter-hash dengan benar.

Cara pakai:
    python seed.py
"""
from app import create_app
from models import db, User, Dosen, Mahasiswa, Prodi

app = create_app()

with app.app_context():
    # Pastikan prodi sudah ada (harusnya sudah dari schema.sql)
    prodi = Prodi.query.first()
    if not prodi:
        prodi = Prodi(kode_prodi="TI", nama_prodi="Teknik Informatika", jenjang="S1")
        db.session.add(prodi)
        db.session.commit()

    # ---- Admin ----
    if not User.query.filter_by(username="admin").first():
        admin = User(username="admin", email="admin@kampus.ac.id", role="admin")
        admin.set_password("admin123")
        db.session.add(admin)

    # ---- Dosen ----
    if not User.query.filter_by(username="dosen1").first():
        dosen_user = User(username="dosen1", email="dosen1@kampus.ac.id", role="dosen")
        dosen_user.set_password("dosen123")
        db.session.add(dosen_user)
        db.session.flush()

        dosen_profile = Dosen(
            user_id=dosen_user.id,
            nidn="0011223344",
            nama_lengkap="Dr. Budi Santoso, M.Kom",
            prodi_id=prodi.id,
        )
        db.session.add(dosen_profile)

    # ---- Mahasiswa ----
    if not User.query.filter_by(username="mhs1").first():
        mhs_user = User(username="mhs1", email="mhs1@kampus.ac.id", role="mahasiswa")
        mhs_user.set_password("mhs123")
        db.session.add(mhs_user)
        db.session.flush()

        mhs_profile = Mahasiswa(
            user_id=mhs_user.id,
            nim="2021010001",
            nama_lengkap="Andi Wijaya",
            prodi_id=prodi.id,
            semester=7,
        )
        db.session.add(mhs_profile)

    db.session.commit()
    print("Seed data berhasil dibuat!")
    print("Login admin    -> username: admin   | password: admin123")
    print("Login dosen    -> username: dosen1  | password: dosen123")
    print("Login mahasiswa-> username: mhs1     | password: mhs123")
