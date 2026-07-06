from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from models import (
    db, User, Mahasiswa, Dosen, Prodi, PengajuanJudul,
    Jadwal, JadwalPenguji, Seminar, Sidang, Pengaturan
)
from routes.decorators import role_required

admin_bp = Blueprint("admin", __name__)


def username_or_email_exists(username, email):
    return (
        User.query.filter_by(username=username).first()
        or User.query.filter_by(email=email).first()
    )


@admin_bp.route("/dashboard")
@login_required
@role_required("admin")
def dashboard():
    stats = {
        "total_mahasiswa": Mahasiswa.query.count(),
        "total_dosen": Dosen.query.count(),
        "total_prodi": Prodi.query.count(),
        "total_pengajuan": PengajuanJudul.query.count(),
        "pengajuan_pending": PengajuanJudul.query.filter_by(status="diajukan").count(),
    }
    return render_template("admin/dashboard.html", stats=stats)


# ---------------- DATA MAHASISWA ----------------
@admin_bp.route("/data-mahasiswa")
@login_required
@role_required("admin")
def data_mahasiswa():
    mahasiswa_list = Mahasiswa.query.all()
    return render_template("admin/data_mahasiswa.html", mahasiswa_list=mahasiswa_list)


@admin_bp.route("/data-mahasiswa/tambah", methods=["GET", "POST"])
@login_required
@role_required("admin")
def tambah_mahasiswa():
    prodi_list = Prodi.query.all()
    dosen_list = Dosen.query.all()

    if request.method == "POST":
        username = request.form.get("username")
        email = request.form.get("email")
        password = request.form.get("password")
        nim = request.form.get("nim")

        if username_or_email_exists(username, email):
            flash("Username atau email sudah digunakan.", "danger")
            return redirect(url_for("admin.tambah_mahasiswa"))

        if Mahasiswa.query.filter_by(nim=nim).first():
            flash("NIM sudah terdaftar.", "danger")
            return redirect(url_for("admin.tambah_mahasiswa"))

        user = User(username=username, email=email, role="mahasiswa")
        user.set_password(password)
        db.session.add(user)
        db.session.flush()

        mhs = Mahasiswa(
            user_id=user.id,
            nim=nim,
            nama_lengkap=request.form.get("nama_lengkap"),
            prodi_id=request.form.get("prodi_id") or None,
            semester=request.form.get("semester") or 1,
            no_hp=request.form.get("no_hp"),
            dosen_pembimbing_id=request.form.get("dosen_pembimbing_id") or None,
        )
        db.session.add(mhs)
        db.session.commit()
        flash("Mahasiswa baru berhasil ditambahkan.", "success")
        return redirect(url_for("admin.data_mahasiswa"))

    return render_template(
        "admin/tambah_mahasiswa.html", prodi_list=prodi_list, dosen_list=dosen_list
    )


@admin_bp.route("/data-mahasiswa/edit/<int:id>", methods=["GET", "POST"])
@login_required
@role_required("admin")
def edit_mahasiswa(id):
    mhs = Mahasiswa.query.get_or_404(id)
    prodi_list = Prodi.query.all()
    dosen_list = Dosen.query.all()

    if request.method == "POST":
        mhs.nama_lengkap = request.form.get("nama_lengkap")
        mhs.prodi_id = request.form.get("prodi_id") or None
        mhs.semester = request.form.get("semester") or 1
        mhs.no_hp = request.form.get("no_hp")
        mhs.dosen_pembimbing_id = request.form.get("dosen_pembimbing_id") or None

        new_password = request.form.get("password")
        if new_password:
            mhs.user.set_password(new_password)

        db.session.commit()
        flash("Data mahasiswa berhasil diperbarui.", "success")
        return redirect(url_for("admin.data_mahasiswa"))

    return render_template(
        "admin/edit_mahasiswa.html", mhs=mhs, prodi_list=prodi_list, dosen_list=dosen_list
    )


@admin_bp.route("/data-mahasiswa/hapus/<int:id>", methods=["POST"])
@login_required
@role_required("admin")
def hapus_mahasiswa(id):
    mhs = Mahasiswa.query.get_or_404(id)
    user = mhs.user
    db.session.delete(mhs)
    if user:
        db.session.delete(user)
    db.session.commit()
    flash("Data mahasiswa berhasil dihapus.", "success")
    return redirect(url_for("admin.data_mahasiswa"))


# ---------------- DATA DOSEN ----------------
@admin_bp.route("/data-dosen")
@login_required
@role_required("admin")
def data_dosen():
    dosen_list = Dosen.query.all()
    return render_template("admin/data_dosen.html", dosen_list=dosen_list)


@admin_bp.route("/data-dosen/tambah", methods=["GET", "POST"])
@login_required
@role_required("admin")
def tambah_dosen():
    prodi_list = Prodi.query.all()

    if request.method == "POST":
        username = request.form.get("username")
        email = request.form.get("email")
        password = request.form.get("password")
        nidn = request.form.get("nidn")

        if username_or_email_exists(username, email):
            flash("Username atau email sudah digunakan.", "danger")
            return redirect(url_for("admin.tambah_dosen"))

        if Dosen.query.filter_by(nidn=nidn).first():
            flash("NIDN sudah terdaftar.", "danger")
            return redirect(url_for("admin.tambah_dosen"))

        user = User(username=username, email=email, role="dosen")
        user.set_password(password)
        db.session.add(user)
        db.session.flush()

        dosen = Dosen(
            user_id=user.id,
            nidn=nidn,
            nama_lengkap=request.form.get("nama_lengkap"),
            prodi_id=request.form.get("prodi_id") or None,
            no_hp=request.form.get("no_hp"),
            jabatan_fungsional=request.form.get("jabatan_fungsional"),
        )
        db.session.add(dosen)
        db.session.commit()
        flash("Dosen baru berhasil ditambahkan.", "success")
        return redirect(url_for("admin.data_dosen"))

    return render_template("admin/tambah_dosen.html", prodi_list=prodi_list)


@admin_bp.route("/data-dosen/edit/<int:id>", methods=["GET", "POST"])
@login_required
@role_required("admin")
def edit_dosen(id):
    dosen = Dosen.query.get_or_404(id)
    prodi_list = Prodi.query.all()

    if request.method == "POST":
        dosen.nama_lengkap = request.form.get("nama_lengkap")
        dosen.prodi_id = request.form.get("prodi_id") or None
        dosen.no_hp = request.form.get("no_hp")
        dosen.jabatan_fungsional = request.form.get("jabatan_fungsional")

        new_password = request.form.get("password")
        if new_password:
            dosen.user.set_password(new_password)

        db.session.commit()
        flash("Data dosen berhasil diperbarui.", "success")
        return redirect(url_for("admin.data_dosen"))

    return render_template("admin/edit_dosen.html", dosen=dosen, prodi_list=prodi_list)


@admin_bp.route("/data-dosen/hapus/<int:id>", methods=["POST"])
@login_required
@role_required("admin")
def hapus_dosen(id):
    dosen = Dosen.query.get_or_404(id)
    user = dosen.user
    db.session.delete(dosen)
    if user:
        db.session.delete(user)
    db.session.commit()
    flash("Data dosen berhasil dihapus.", "success")
    return redirect(url_for("admin.data_dosen"))


# ---------------- DATA PRODI ----------------
@admin_bp.route("/data-prodi", methods=["GET", "POST"])
@login_required
@role_required("admin")
def data_prodi():
    if request.method == "POST":
        prodi = Prodi(
            kode_prodi=request.form.get("kode_prodi"),
            nama_prodi=request.form.get("nama_prodi"),
            jenjang=request.form.get("jenjang"),
        )
        db.session.add(prodi)
        db.session.commit()
        flash("Prodi berhasil ditambahkan.", "success")
        return redirect(url_for("admin.data_prodi"))

    prodi_list = Prodi.query.all()
    return render_template("admin/data_prodi.html", prodi_list=prodi_list)


@admin_bp.route("/data-prodi/edit/<int:id>", methods=["GET", "POST"])
@login_required
@role_required("admin")
def edit_prodi(id):
    prodi = Prodi.query.get_or_404(id)

    if request.method == "POST":
        prodi.kode_prodi = request.form.get("kode_prodi")
        prodi.nama_prodi = request.form.get("nama_prodi")
        prodi.jenjang = request.form.get("jenjang")
        db.session.commit()
        flash("Data prodi berhasil diperbarui.", "success")
        return redirect(url_for("admin.data_prodi"))

    return render_template("admin/edit_prodi.html", prodi=prodi)


@admin_bp.route("/data-prodi/hapus/<int:id>", methods=["POST"])
@login_required
@role_required("admin")
def hapus_prodi(id):
    prodi = Prodi.query.get_or_404(id)
    db.session.delete(prodi)
    db.session.commit()
    flash("Prodi berhasil dihapus.", "success")
    return redirect(url_for("admin.data_prodi"))


# ---------------- PENGAJUAN (monitoring semua pengajuan judul) ----------------
@admin_bp.route("/pengajuan")
@login_required
@role_required("admin")
def pengajuan():
    pengajuan_list = PengajuanJudul.query.all()
    return render_template("admin/pengajuan.html", pengajuan_list=pengajuan_list)


# ---------------- PENJADWALAN ----------------
@admin_bp.route("/penjadwalan", methods=["GET", "POST"])
@login_required
@role_required("admin")
def penjadwalan():
    if request.method == "POST":
        jadwal = Jadwal(
            mahasiswa_id=request.form.get("mahasiswa_id"),
            jenis=request.form.get("jenis"),
            tanggal=request.form.get("tanggal"),
            waktu=request.form.get("waktu"),
            ruangan=request.form.get("ruangan"),
            keterangan=request.form.get("keterangan"),
        )
        db.session.add(jadwal)
        db.session.commit()
        flash("Jadwal berhasil dibuat.", "success")
        return redirect(url_for("admin.penjadwalan"))

    jadwal_list = Jadwal.query.order_by(Jadwal.tanggal).all()
    mahasiswa_list = Mahasiswa.query.all()
    return render_template(
        "admin/penjadwalan.html", jadwal_list=jadwal_list, mahasiswa_list=mahasiswa_list
    )


# ---------------- LAPORAN ----------------
@admin_bp.route("/laporan")
@login_required
@role_required("admin")
def laporan():
    total_lulus_sidang = Sidang.query.filter_by(status_kelulusan="lulus").count()
    total_lulus_seminar = Seminar.query.filter_by(status="lulus").count()
    per_prodi = db.session.query(
        Prodi.nama_prodi, db.func.count(Mahasiswa.id)
    ).outerjoin(Mahasiswa, Mahasiswa.prodi_id == Prodi.id).group_by(Prodi.id).all()

    return render_template(
        "admin/laporan.html",
        total_lulus_sidang=total_lulus_sidang,
        total_lulus_seminar=total_lulus_seminar,
        per_prodi=per_prodi,
    )


# ---------------- PENGATURAN ----------------
@admin_bp.route("/pengaturan", methods=["GET", "POST"])
@login_required
@role_required("admin")
def pengaturan():
    setting = Pengaturan.query.first()
    if not setting:
        setting = Pengaturan()
        db.session.add(setting)
        db.session.commit()

    if request.method == "POST":
        setting.nama_aplikasi = request.form.get("nama_aplikasi")
        setting.tahun_akademik = request.form.get("tahun_akademik")
        setting.email_kontak = request.form.get("email_kontak")
        setting.no_kontak = request.form.get("no_kontak")
        setting.alamat = request.form.get("alamat")
        db.session.commit()
        flash("Pengaturan berhasil disimpan.", "success")
        return redirect(url_for("admin.pengaturan"))

    return render_template("admin/pengaturan.html", setting=setting)
