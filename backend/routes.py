from flask import request, jsonify, Blueprint
from flask_jwt_extended import create_access_token
from flask_mail import Mail, Message
from itsdangerous import URLSafeTimedSerializer
from models import db, User, bcrypt
import os

auth_bp = Blueprint('auth', __name__)
mail = Mail()
s = URLSafeTimedSerializer(os.environ.get('SECRET_KEY', 'your-secret-key'))

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'message': 'Email already exists'}), 409
    hashed_pw = bcrypt.generate_password_hash(data['password']).decode('utf-8')
    user = User(username=data['username'], email=data['email'], password=hashed_pw)
    db.session.add(user)
    db.session.commit()
    return jsonify({'message': 'User registered'}), 201

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    user = User.query.filter_by(email=data['email']).first()
    if user and user.check_password(data['password']):
        access_token = create_access_token(identity=user.email)
        return jsonify({'message': 'Login successful', 'token': access_token}), 200
    return jsonify({'message': 'Invalid credentials'}), 401

@auth_bp.route('/forgot-password', methods=['POST'])
def forgot_password():
    data = request.get_json()
    user = User.query.filter_by(email=data['email']).first()
    if not user:
        return jsonify({'message': 'Email not found'}), 404

    token = s.dumps(user.email, salt='email-reset')
    link = f"http://localhost:5000/reset-password/{token}"
    msg = Message('Password Reset Request',
                  sender='your_gmail@gmail.com',
                  recipients=[user.email])
    msg.body = f"Hi {user.username}, reset your password here: {link}"
    mail.send(msg)
    return jsonify({'message': 'Reset email sent'}), 200

@auth_bp.route('/reset-password/<token>', methods=['POST'])
def reset_password(token):
    try:
        email = s.loads(token, salt='email-reset', max_age=3600)
    except Exception:
        return jsonify({'message': 'Invalid or expired token'}), 400

    data = request.get_json()
    user = User.query.filter_by(email=email).first()
    if user:
        hashed_pw = bcrypt.generate_password_hash(data['password']).decode('utf-8')
        user.password = hashed_pw
        db.session.commit()
        return jsonify({'message': 'Password updated'}), 200
    return jsonify({'message': 'User not found'}), 404