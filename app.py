from flask import Flask, render_template
from flask_login import LoginManager
from config import Config
from models import db, User

# Import blueprints
from routes.auth import auth_bp
from routes.mahasiswa import mahasiswa_bp
from routes.dosen import dosen_bp
from routes.admin import admin_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # ---- Init extensions ----
    db.init_app(app)

    login_manager = LoginManager()
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Silakan login terlebih dahulu."
    login_manager.login_message_category = "warning"
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # ---- Register blueprints ----
    app.register_blueprint(auth_bp)
    app.register_blueprint(mahasiswa_bp, url_prefix="/mahasiswa")
    app.register_blueprint(dosen_bp, url_prefix="/dosen")
    app.register_blueprint(admin_bp, url_prefix="/admin")

    # ---- Halaman publik ----
    @app.route("/")
    def home():
        return render_template("public/home.html")

    @app.route("/tentang")
    def tentang():
        return render_template("public/tentang.html")

    @app.route("/kontak")
    def kontak():
        return render_template("public/kontak.html")

    # ---- Error handlers ----
    @app.errorhandler(403)
    def forbidden(e):
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def not_found(e):
        return render_template("errors/404.html"), 404

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)
