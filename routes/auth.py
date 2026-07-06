from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from models import db, User, Mahasiswa, Dosen, Prodi

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for(f"{current_user.role}.dashboard"))

    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        user = User.query.filter_by(username=username).first()

        if user and user.check_password(password):
            login_user(user)
            flash(f"Selamat datang, {user.username}!", "success")
            return redirect(url_for(f"{user.role}.dashboard"))

        flash("Username atau password salah.", "danger")

    return render_template("auth/login.html")


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    prodi_list = Prodi.query.all()

    if request.method == "POST":
        username = request.form.get("username")
        email = request.form.get("email")
        password = request.form.get("password")
        nama_lengkap = request.form.get("nama_lengkap")
        nim = request.form.get("nim")
        prodi_id = request.form.get("prodi_id")

        if User.query.filter_by(username=username).first():
            flash("Username sudah digunakan.", "danger")
            return redirect(url_for("auth.register"))

        if User.query.filter_by(email=email).first():
            flash("Email sudah terdaftar.", "danger")
            return redirect(url_for("auth.register"))

        # Registrasi mandiri hanya untuk role mahasiswa
        new_user = User(username=username, email=email, role="mahasiswa")
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.flush()  # supaya new_user.id tersedia

        new_mhs = Mahasiswa(
            user_id=new_user.id,
            nim=nim,
            nama_lengkap=nama_lengkap,
            prodi_id=prodi_id,
        )
        db.session.add(new_mhs)
        db.session.commit()

        flash("Registrasi berhasil, silakan login.", "success")
        return redirect(url_for("auth.login"))

    return render_template("auth/register.html", prodi_list=prodi_list)


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Anda telah logout.", "info")
    return redirect(url_for("home"))
