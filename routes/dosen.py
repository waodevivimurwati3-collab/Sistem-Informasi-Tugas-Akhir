from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models import db, Dosen, Mahasiswa, PengajuanJudul, Proposal, Revisi, Jadwal, Seminar, Sidang
from routes.decorators import role_required

dosen_bp = Blueprint("dosen", __name__)


def get_profil():
    return Dosen.query.filter_by(user_id=current_user.id).first()


@dosen_bp.route("/dashboard")
@login_required
@role_required("dosen")
def dashboard():
    profil = get_profil()
    total_bimbingan = Mahasiswa.query.filter_by(dosen_pembimbing_id=profil.id).count()
    total_pending = PengajuanJudul.query.filter_by(dosen_id=profil.id, status="diajukan").count()
    return render_template(
        "dosen/dashboard.html",
        profil=profil,
        total_bimbingan=total_bimbingan,
        total_pending=total_pending,
    )


@dosen_bp.route("/daftar-mahasiswa")
@login_required
@role_required("dosen")
def daftar_mahasiswa():
    profil = get_profil()
    mahasiswa_list = Mahasiswa.query.filter_by(dosen_pembimbing_id=profil.id).all()
    return render_template("dosen/daftar_mahasiswa.html", mahasiswa_list=mahasiswa_list)


@dosen_bp.route("/persetujuan-judul", methods=["GET", "POST"])
@login_required
@role_required("dosen")
def persetujuan_judul():
    profil = get_profil()

    if request.method == "POST":
        pengajuan_id = request.form.get("pengajuan_id")
        aksi = request.form.get("aksi")  # 'setuju' atau 'tolak'
        catatan = request.form.get("catatan")

        pengajuan = PengajuanJudul.query.get(pengajuan_id)
        if pengajuan:
            pengajuan.status = "disetujui" if aksi == "setuju" else "ditolak"
            pengajuan.catatan_dosen = catatan

            # Jika disetujui, jadikan dosen ini sebagai pembimbing mahasiswa
            if aksi == "setuju":
                mhs = Mahasiswa.query.get(pengajuan.mahasiswa_id)
                mhs.dosen_pembimbing_id = profil.id

            db.session.commit()
            flash("Status pengajuan judul berhasil diperbarui.", "success")

        return redirect(url_for("dosen.persetujuan_judul"))

    pengajuan_list = PengajuanJudul.query.filter_by(dosen_id=profil.id).all()
    return render_template("dosen/persetujuan_judul.html", pengajuan_list=pengajuan_list)


@dosen_bp.route("/revisi", methods=["GET", "POST"])
@login_required
@role_required("dosen")
def revisi():
    profil = get_profil()

    if request.method == "POST":
        proposal_id = request.form.get("proposal_id")
        catatan_revisi = request.form.get("catatan_revisi")

        revisi_baru = Revisi(
            proposal_id=proposal_id,
            dosen_id=profil.id,
            catatan_revisi=catatan_revisi,
        )
        db.session.add(revisi_baru)

        proposal = Proposal.query.get(proposal_id)
        proposal.status = "revisi"

        db.session.commit()
        flash("Catatan revisi berhasil dikirim ke mahasiswa.", "success")
        return redirect(url_for("dosen.revisi"))

    mahasiswa_ids = [m.id for m in Mahasiswa.query.filter_by(dosen_pembimbing_id=profil.id).all()]
    proposal_list = Proposal.query.filter(Proposal.mahasiswa_id.in_(mahasiswa_ids)).all() if mahasiswa_ids else []
    return render_template("dosen/revisi.html", proposal_list=proposal_list)


@dosen_bp.route("/seminar", methods=["GET", "POST"])
@login_required
@role_required("dosen")
def seminar():
    if request.method == "POST":
        jadwal_id = request.form.get("jadwal_id")
        mahasiswa_id = request.form.get("mahasiswa_id")
        nilai = request.form.get("nilai")
        status = request.form.get("status")
        catatan = request.form.get("catatan")

        hasil = Seminar(
            jadwal_id=jadwal_id,
            mahasiswa_id=mahasiswa_id,
            nilai=nilai,
            status=status,
            catatan=catatan,
        )
        db.session.add(hasil)
        db.session.commit()
        flash("Nilai seminar berhasil disimpan.", "success")
        return redirect(url_for("dosen.seminar"))

    jadwal_list = Jadwal.query.filter_by(jenis="seminar_proposal").all()
    return render_template("dosen/seminar.html", jadwal_list=jadwal_list)


@dosen_bp.route("/sidang", methods=["GET", "POST"])
@login_required
@role_required("dosen")
def sidang():
    if request.method == "POST":
        jadwal_id = request.form.get("jadwal_id")
        mahasiswa_id = request.form.get("mahasiswa_id")
        nilai = request.form.get("nilai")
        status_kelulusan = request.form.get("status_kelulusan")
        catatan = request.form.get("catatan")

        hasil = Sidang(
            jadwal_id=jadwal_id,
            mahasiswa_id=mahasiswa_id,
            nilai=nilai,
            status_kelulusan=status_kelulusan,
            catatan=catatan,
        )
        db.session.add(hasil)
        db.session.commit()
        flash("Nilai sidang berhasil disimpan.", "success")
        return redirect(url_for("dosen.sidang"))

    jadwal_list = Jadwal.query.filter_by(jenis="sidang_akhir").all()
    return render_template("dosen/sidang.html", jadwal_list=jadwal_list)
