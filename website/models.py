from website import db
from flask_login import UserMixin


class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(150), unique=True)
    password = db.Column(db.String(500))
    first_name = db.Column(db.String(150))
    last_name = db.Column(db.String(150))
    phone = db.Column(db.String(50))
    type = db.Column(db.String(10))
    
class Attendees(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    reg_id = db.Column(db.String(50), unique=True, nullable=False)
    name = db.Column(db.String(150), nullable=False)
    course = db.Column(db.String(200))
    interests = db.Column(db.String(250))
    segment = db.Column(db.String(100))
    consent = db.Column(db.String(20))
    status = db.Column(db.String(100))
    
class DashboardItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    section = db.Column(db.String(50), nullable=False)
    label = db.Column(db.String(300), nullable=False)
    value = db.Column(db.String(100))
    percent = db.Column(db.Integer, default=0)