from app import db
from flask_login import UserMixin
from datetime import datetime

# User model
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    analyses = db.relationship('SkinAnalysis', backref='user', lazy=True)

# Skin Analysis model to store analysis results
class SkinAnalysis(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    date = db.Column(db.DateTime, default=datetime.utcnow)
    skin_type = db.Column(db.String(50))
    moisture_level = db.Column(db.Float)
    oil_level = db.Column(db.Float)
    sensitivity = db.Column(db.Float)
    pigmentation = db.Column(db.Float)
    wrinkles = db.Column(db.Float)
    acne = db.Column(db.Float)
    
# Product model
class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    brand = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50), nullable=False)
    price = db.Column(db.Float, nullable=False)
    description = db.Column(db.Text, nullable=False)
    for_skin_type = db.Column(db.String(100))
    for_concern = db.Column(db.String(100))
    ingredients = db.Column(db.Text)
