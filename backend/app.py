from flask import Flask
from flask_jwt_extended import JWTManager
from flask_mail import Mail
from config import Config
from models import db, bcrypt
from routes import auth_bp, mail

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    bcrypt.init_app(app)
    JWTManager(app)
    mail.init_app(app)

    with app.app_context():
        if not os.path.exists('instance'):
            os.makedirs('instance')
        db.create_all()

    app.register_blueprint(auth_bp)
    return app