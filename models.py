from flask import current_app
from flask_login import UserMixin
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from flask import *

db = SQLAlchemy()



class Role(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    users = db.relationship("User", back_populates="role")



class User(db.Model, UserMixin):
    __tablename__ = "users"   # ✅ add this line

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(80), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(128), nullable=False)
    role_id = db.Column(db.Integer, db.ForeignKey("role.id"), nullable=False)
    role = db.relationship("Role", back_populates="users", lazy=True)
    last_login = db.Column(db.DateTime, default=datetime.utcnow)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.Boolean, default=False)
  
    def update_last_login(self):
        self.last_login = datetime.utcnow()
        db.session.commit()

class Property(db.Model):
    __tablename__ = "properties"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)

    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    user = db.relationship("User", backref="properties")

    bedrooms = db.Column(db.Integer)
    bathrooms = db.Column(db.Float)
    living_area = db.Column(db.Integer)
    lot_area = db.Column(db.Integer)
    floors = db.Column(db.Float)
    waterfront = db.Column(db.Boolean)
    views = db.Column(db.Integer)
    condition = db.Column(db.Integer)
    grade = db.Column(db.Integer)
    area_house = db.Column(db.Integer)
    basement_area = db.Column(db.Integer)
    renovation_year = db.Column(db.Integer)
    postal_code = db.Column(db.Integer)
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    region = db.Column(db.String(100))
    living_area_renov = db.Column(db.Integer)
    lot_area_renov = db.Column(db.Integer)
    nearby_schools = db.Column(db.Integer)
    distance_airport = db.Column(db.Float)
    price = db.Column(db.Integer)
    house_age = db.Column(db.Integer)
    predicted_price = db.Column(db.Float)
    feature_quality_score = db.Column(db.Float)
    price_score = db.Column(db.Float)
    raw_rating = db.Column(db.Float)
    rating = db.Column(db.Float)





class UserBookmark(db.Model):
    __tablename__ = "user_bookmarks"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    property_id = db.Column(db.Integer, db.ForeignKey("properties.id"), nullable=False)

    # Optional: Timestamp for when the bookmark was added
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    # Optional: Relationship to Property (if you want to use joined loading)
    property = db.relationship("Property", backref="bookmarked_by")
