import os
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from models import db, Mahasiswa, PengajuanJudul, Proposal, Revisi, Jadwal, Dosen
from routes.decorators import role_required

mahasiswa_bp = Blueprint("mahasiswa", __name__)


def get_profil():
    return Mahasiswa.query.filter_by(user_id=current_user.id).first()


@mahasiswa_bp.route("/dashboard")
@login_required
@role_required("mahasiswa")
def dashboard():
    profil = get_profil()
    total_pengajuan = PengajuanJudul.query.filter_by(mahasiswa_id=profil.id).count()
    total_jadwal = Jadwal.query.filter_by(mahasiswa_id=profil.id).count()
    return render_template(
        "mahasiswa/dashboard.html",
        profil=profil,
        total_pengajuan=total_pengajuan,
        total_jadwal=total_jadwal,
    )


@mahasiswa_bp.route("/ajukan-judul", methods=["GET", "POST"])
@login_required
@role_required("mahasiswa")
def ajukan_judul():
    profil = get_profil()
    dosen_list = Dosen.query.all()

    if request.method == "POST":
        judul = PengajuanJudul(
            mahasiswa_id=profil.id,
            judul=request.form.get("judul"),
            deskripsi=request.form.get("deskripsi"),
            dosen_id=request.form.get("dosen_id") or None,
        )
        db.session.add(judul)
        db.session.commit()
        flash("Judul berhasil diajukan, menunggu persetujuan dosen.", "success")
        return redirect(url_for("mahasiswa.status"))

    return render_template("mahasiswa/ajukan_judul.html", dosen_list=dosen_list)


@mahasiswa_bp.route("/upload-proposal", methods=["GET", "POST"])
@login_required
@role_required("mahasiswa")
def upload_proposal():
    profil = get_profil()
    pengajuan_disetujui = PengajuanJudul.query.filter_by(
        mahasiswa_id=profil.id, status="disetujui"
    ).all()

    if request.method == "POST":
        file = request.files.get("file_proposal")
        pengajuan_id = request.form.get("pengajuan_judul_id")

        if file and file.filename.rsplit(".", 1)[-1].lower() in current_app.config["ALLOWED_EXTENSIONS"]:
            filename = secure_filename(f"proposal_{profil.nim}_{file.filename}")
            filepath = os.path.join(current_app.config["UPLOAD_FOLDER"], filename)
            file.save(filepath)

            proposal = Proposal(
                pengajuan_judul_id=pengajuan_id,
                mahasiswa_id=profil.id,
                file_path=filename,
            )
            db.session.add(proposal)
            db.session.commit()
            flash("Proposal berhasil diunggah.", "success")
            return redirect(url_for("mahasiswa.status"))
        else:
            flash("File tidak valid. Gunakan format PDF/DOC/DOCX.", "danger")

    return render_template(
        "mahasiswa/upload_proposal.html", pengajuan_list=pengajuan_disetujui
    )


@mahasiswa_bp.route("/status")
@login_required
@role_required("mahasiswa")
def status():
    profil = get_profil()
    pengajuan_list = PengajuanJudul.query.filter_by(mahasiswa_id=profil.id).all()
    proposal_list = Proposal.query.filter_by(mahasiswa_id=profil.id).all()
    return render_template(
        "mahasiswa/status.html",
        pengajuan_list=pengajuan_list,
        proposal_list=proposal_list,
    )


@mahasiswa_bp.route("/revisi")
@login_required
@role_required("mahasiswa")
def revisi():
    profil = get_profil()
    proposal_ids = [p.id for p in Proposal.query.filter_by(mahasiswa_id=profil.id).all()]
    revisi_list = Revisi.query.filter(Revisi.proposal_id.in_(proposal_ids)).all() if proposal_ids else []
    return render_template("mahasiswa/revisi.html", revisi_list=revisi_list)


@mahasiswa_bp.route("/jadwal")
@login_required
@role_required("mahasiswa")
def jadwal():
    profil = get_profil()
    jadwal_list = Jadwal.query.filter_by(mahasiswa_id=profil.id).order_by(Jadwal.tanggal).all()
    return render_template("mahasiswa/jadwal.html", jadwal_list=jadwal_list)


@mahasiswa_bp.route("/profil", methods=["GET", "POST"])
@login_required
@role_required("mahasiswa")
def profil():
    data = get_profil()

    if request.method == "POST":
        data.nama_lengkap = request.form.get("nama_lengkap")
        data.no_hp = request.form.get("no_hp")
        data.semester = request.form.get("semester")
        db.session.commit()
        flash("Profil berhasil diperbarui.", "success")
        return redirect(url_for("mahasiswa.profil"))

    return render_template("mahasiswa/profil.html", profil=data)
