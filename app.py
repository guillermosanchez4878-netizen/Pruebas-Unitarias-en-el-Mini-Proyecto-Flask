from flask import Flask, render_template, request, redirect
from flask_login import LoginManager, login_required, current_user
from db_setup import db  # Asumo que db_setup.py contiene db = SQLAlchemy()
import controllers
from auth.routes import auth_bp
from api import api_bp
from models import User

# Diccionario de configuraciones para pruebas y desarrollo
config = {
    'development': {
        'SQLALCHEMY_DATABASE_URI': 'mysql+pymysql://root:memo123.@localhost/juegos',
        'SQLALCHEMY_TRACK_MODIFICATIONS': False,
        'SECRET_KEY': 'clave_super_segura_12345'
    },
    'testing': {
        # ¡Usamos una base de datos SQLite en memoria para pruebas rápidas!
        'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:',
        'SQLALCHEMY_TRACK_MODIFICATIONS': False,
        'SECRET_KEY': 'testing_secret_key'
    }
}

def create_app(config_name):
    # Crear la instancia de Flask
    app = Flask(__name__)

    # Cargar configuración (development o testing)
    app.config.update(config.get(config_name, {}))

    # Inicializar las extensiones con la app
    db.init_app(app)
    
    # Configuración de LoginManager
    login_manager = LoginManager(app)
    login_manager.login_view = 'auth.login'
    
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Registrar Blueprints
    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(api_bp)

    # ---------------- RUTAS DE VIDEOJUEGOS (CRUD WEB) ----------------
    # (Mover todas tus rutas @app.route a una función o Blueprint si es muy grande)
    @app.route("/")
    @app.route("/juegos")
    @login_required
    def juegos():
        juegos_data = controllers.obtener_juegos()
        return render_template("juegos.html", juegos=juegos_data, usuario=current_user)

    # ... (Mueve el resto de tus rutas @app.route aquí dentro de create_app) ...
    # Asegúrate de usar 'juegos_data' o cambiar el nombre de la variable 'juegos' para no confundir con la ruta.

    return app

# Bloque de ejecución principal para correr la aplicación en modo desarrollo
if __name__ == "__main__":
    app_dev = create_app('development')
    with app_dev.app_context():
        # Crea las tablas solo si estamos en desarrollo
        db.create_all()
    app_dev.run(port=8000, debug=True)