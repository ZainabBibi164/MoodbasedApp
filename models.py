from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
import json
from datetime import datetime

db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    current_mood = db.Column(db.String(50), default='happy.png')
    share_streak = db.Column(db.Boolean, default=False)
    avatar_type = db.Column(db.String(20), default='male')
    share_profile = db.Column(db.Boolean, default=False)
    badges = db.Column(db.Text, default='[]')  # JSON string

    # This creates mood.user automatically
    moods = db.relationship('Mood', backref='user', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def add_badge(self, badge):
        badges = json.loads(self.badges)
        if badge not in badges:
            badges.append(badge)
            self.badges = json.dumps(badges)
            db.session.commit()

    def remove_badge(self, badge):
        badges = json.loads(self.badges)
        if badge in badges:
            badges.remove(badge)
            self.badges = json.dumps(badges)
            db.session.commit()

    def get_badges(self):
        return json.loads(self.badges)

    @property
    def is_authenticated(self):
        return True

    @property
    def is_active(self):
        return True

    @property
    def is_anonymous(self):
        return False

    def get_id(self):
        return str(self.id)


class Mood(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    date = db.Column(db.DateTime, default=datetime.utcnow)
    mood_icon = db.Column(db.String(50), nullable=False)
    note = db.Column(db.Text)
    is_public = db.Column(db.Boolean, default=False)

    # DO NOT add: user = db.relationship('User')
    # It's created automatically by backref='user' above