# models.py
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime
import json

db = SQLAlchemy()

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(140), unique=True, nullable=False)
    name = db.Column(db.String(120), nullable=True)
    password_hash = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class QuizResponse(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    answers = db.Column(db.Text, nullable=False)
    strengths = db.Column(db.Text)
    recommended = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Course(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    domain = db.Column(db.String(200), nullable=False)
    title = db.Column(db.String(300), nullable=False)
    description = db.Column(db.Text)
    roadmap = db.Column(db.Text)
    resources = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        rd = []
        rs = []
        try:
            rd = json.loads(self.roadmap) if self.roadmap else []
        except:
            rd = [self.roadmap] if self.roadmap else []
        try:
            rs = json.loads(self.resources) if self.resources else []
        except:
            rs = []
        return {
            "id": self.id,
            "domain": self.domain,
            "title": self.title,
            "description": self.description,
            "roadmap": rd,
            "resources": rs
        }
