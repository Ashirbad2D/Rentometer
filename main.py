from sqlite3 import IntegrityError
from flask import *
from models import *
from fpdf import FPDF
import requests
from sqlalchemy.orm import aliased
from sqlalchemy import inspect # Make sure to import 'inspect'
from flask_login import LoginManager, login_user, logout_user, login_required

import fitz  
import json
import os
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import func
from flask_cors import cross_origin, CORS
from flask_jwt_extended import (
    JWTManager
    
)

import joblib
import numpy as np
import pandas as pd
from sklearn.preprocessing import MinMaxScaler, RobustScaler, QuantileTransformer
import random
import traceback
from sqlalchemy import func, desc, asc, case


from datetime import datetime, timedelta  # Ensure timedelta is imported


from datetime import datetime, timedelta


import smtplib
import csv
import io
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication

app = Flask(__name__)



app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///database.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["JWT_SECRET_KEY"] = "MSD_THALA_GOAT"
app.secret_key = "your_secret_key_here"  # Flask session secret key
# Session configuration
app.config["SESSION_TYPE"] = "filesystem"  # Use filesystem to store sessions
app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(
    days=7
)  # Optional: Set session expiration time

app.config['MAIL_SERVER'] = 'localhost'
app.config['MAIL_PORT'] = 1025
app.config['MAIL_USE_TLS'] = False
app.config['MAIL_USERNAME'] = None
app.config['MAIL_PASSWORD'] = None




jwt = JWTManager(app)
CORS(app, resources={r"/*":{'origins':"*"}})


db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))
# Helpers
def validate_date(date_str):
    try:
        return datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S")
    except ValueError:
        return None

def get_user_id_from_session():
    return session.get("user_id")


# Load model artifacts once at startup
model = joblib.load("src/assets/XGBoost_model.pkl")
scaler = joblib.load("src/assets/scaler.pkl")
feature_columns = joblib.load("src/assets/feature_columns.pkl")
robust_scaler = joblib.load("src/assets/robust_scaler.pkl")
minmax_fq = joblib.load("src/assets/minmax_fq.pkl")
qt = joblib.load("src/assets/quantile_transformer.pkl")
minmax_rating = joblib.load("src/assets/minmax_rating.pkl")

#BACKEND FOR THE HOME PAGE
@app.route("/", methods=["GET"])
def home():
    return jsonify({"message": "Welcome to RentOMeter API"}), 200


#BACKEND FOR LOGOUT
@app.route("/logout", methods=["POST"])
@login_required 
@cross_origin(
    origins=["http://localhost:8080"],
    allow_headers=["Content-Type", "Authorization"],
    supports_credentials=True,
)
def logout():
    try:
        # This function from Flask-Login handles clearing the session securely
        logout_user()
        return jsonify({"success": True, "message": "You have been logged out successfully."})
    except Exception as e:
        print(f"🔥 Error in logout: {str(e)}")
        return jsonify({"success": False, "message": "An error occurred during logout."}), 500
    

#BACKEND FOR LOGIN PAGE
@app.route("/login", methods=["POST"])
@cross_origin(
    origins=["http://localhost:8080"],
    allow_headers=["Content-Type", "Authorization"],
    supports_credentials=True,
)
def login():
    data = request.get_json()
    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        return jsonify({"success": False, "message": "Email and password are required"}), 400

    user = User.query.filter_by(email=email).first()

    if not user or user.password != password:
        return jsonify({"success": False, "message": "Invalid credentials"}), 401

    login_user(user)

    session["user_id"] = user.id
    user.update_last_login()

    return jsonify({
        "success": True,
        "message": "Login successful",
        "user": {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "role": user.role.name
        }
    }), 200



#BACKEND FOR THE REGISTER PAGE
@app.route("/register", methods=["POST"])
@cross_origin(
    origins=["http://localhost:8080"],
    allow_headers=["Content-Type", "Authorization"],
    supports_credentials=True,
)
def register():
    data = request.get_json()
    username = data.get("username")
    email = data.get("email")
    password = data.get("password")

    if not username or not email or not password:
        return jsonify({"success": False, "message": "All fields are required"}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({"success": False, "message": "Email already registered"}), 409

    try:
        # Ensure role_id = 1 for USER
        user_role = Role.query.filter_by(name="USER").first()
        if not user_role:
            # Just in case roles weren't added somehow
            user_role = Role(id=1, name="USER")
            db.session.add(user_role)
            db.session.commit()

        new_user = User(
            username=username,
            email=email,
            password=password,  
            role_id=1,  
            status=True
        )
        db.session.add(new_user)
        db.session.commit()

        return jsonify({"success": True, "message": "Registration successful"}), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({"success": False, "message": "Invalid Email ID or Password"}), 500


#BACKEND FOR THE VIEW PROPERTY PAGE FOR USER
@app.route("/filter-properties", methods=["POST"])
@cross_origin(
    origins=["http://localhost:8080"],
    allow_headers=["Content-Type", "Authorization"],
    supports_credentials=True,
)
def filter_properties():
    data = request.get_json()
    query = Property.query

    # Apply filters if provided
    if data.get("minPrice") is not None:
        query = query.filter(Property.price >= data["minPrice"])
    if data.get("maxPrice") is not None:
        query = query.filter(Property.price <= data["maxPrice"])
    if data.get("school") is not None:
        query = query.filter(Property.nearby_schools == data["school"])
    if data.get("airportDistance") is not None:
        query = query.filter(Property.distance_airport <= data["airportDistance"])
    if data.get("bedrooms") is not None:
        query = query.filter(Property.bedrooms >= data["bedrooms"])
    if data.get("bathrooms") is not None:
        query = query.filter(Property.bathrooms >= data["bathrooms"])
    if data.get("floors") is not None:
        query = query.filter(Property.floors == data["floors"])
    if data.get("areaHouse") is not None:
        query = query.filter(Property.area_house <= data["areaHouse"])
    if data.get("basementArea") is not None:
        query = query.filter(Property.basement_area <= data["basementArea"])
    if data.get("waterfront") is not None:
        query = query.filter(Property.waterfront == bool(data["waterfront"]))
    if data.get("views") is not None:
        query = query.filter(Property.views >= data["views"])
    if data.get("condition") is not None:
        query = query.filter(Property.condition >= data["condition"])
    if data.get("houseAge") is not None:
        query = query.filter(Property.house_age <= data["houseAge"])
    if data.get("region"):
        query = query.filter(Property.region == data["region"])

    # Limit the number of results
    top_n = int(data.get("topN", 5))
    properties = query.order_by(Property.rating.desc()).limit(top_n).all()

    def serialize_property(prop):
        return {
        "id": prop.id,
        "price": prop.price,
        "bedrooms": prop.bedrooms,
        "bathrooms": prop.bathrooms,
        "living_area": prop.living_area,
        "lot_area": prop.lot_area,
        "floors": prop.floors,
        "waterfront": prop.waterfront,
        "views": prop.views,
        "condition": prop.condition,
        "grade": prop.grade,
        "area_house": prop.area_house,
        "basement_area": prop.basement_area,
        "renovation_year": prop.renovation_year,
        "postal_code": prop.postal_code,
        "latitude": prop.latitude,
        "longitude": prop.longitude,
        "region":prop.region,
        "living_area_renov": prop.living_area_renov,
        "lot_area_renov": prop.lot_area_renov,
        "nearby_schools": prop.nearby_schools,
        "distance_airport": prop.distance_airport,
        "house_age": prop.house_age,
        "predicted_price": prop.predicted_price,
        "feature_quality_score": round(prop.feature_quality_score, 2) if prop.feature_quality_score else None,
        "price_score": round(prop.price_score, 2) if prop.price_score else None,
        "raw_rating": round(prop.raw_rating, 3) if prop.raw_rating else None,
        "rating": round(prop.rating, 1) if prop.rating else None
    }

    return jsonify({
        "success": True,
        "properties": [serialize_property(p) for p in properties]
    })

#BOOKMARKING THE PROPERTY
@app.route("/bookmark-property", methods=["POST"])
@cross_origin(
    origins=["http://localhost:8080"],
    allow_headers=["Content-Type", "Authorization"],
    supports_credentials=True,
)
def bookmark_property():
    data = request.get_json()
    user_id = data.get("user_id")
    property_id = data.get("property_id")
    action = data.get("action")

    if not user_id or not property_id:
        return jsonify({"success": False, "message": "Missing user_id or property_id"}), 400

    bookmark = UserBookmark.query.filter_by(user_id=user_id, property_id=property_id).first()

    if action == "add":
        if not bookmark:
            new_bookmark = UserBookmark(user_id=user_id, property_id=property_id)
            db.session.add(new_bookmark)
            db.session.commit()
        return jsonify({"success": True, "message": "Bookmarked"})

    elif action == "remove":
        if bookmark:
            db.session.delete(bookmark)
            db.session.commit()
        return jsonify({"success": True, "message": "Bookmark removed"})

    return jsonify({"success": False, "message": "Invalid action"}), 400

#GET BOOKMARK IDS ONLY 
@app.route("/user-bookmarks/<int:user_id>", methods=["GET"])
@cross_origin(origins=["http://localhost:8080"], allow_headers=["Content-Type", "Authorization"], supports_credentials=True)
def get_user_bookmarks(user_id):
    bookmarks = UserBookmark.query.filter_by(user_id=user_id).all()
    property_ids = [bookmark.property_id for bookmark in bookmarks]
    return jsonify({"success": True, "bookmarks": property_ids})



# GET FULL PROPERTY DATA FOR BOOKMARKED PROPERTIES
@app.route("/user-bookmarked-properties/<int:user_id>", methods=["GET"])
@cross_origin(
    origins=["http://localhost:8080"],
    allow_headers=["Content-Type", "Authorization"],
    supports_credentials=True,
)
def get_user_bookmarked_properties(user_id):
    bookmarks = UserBookmark.query.filter_by(user_id=user_id).all()
    property_ids = [b.property_id for b in bookmarks]

    properties = Property.query.filter(Property.id.in_(property_ids)).all()

    def serialize_property(p):
        return {
            "id": p.id,
            "bedrooms": p.bedrooms,
            "bathrooms": p.bathrooms,
            "living_area": p.living_area,
            "floors": p.floors,
            "condition": p.condition,
            "nearby_schools": p.nearby_schools,
            "distance_airport": p.distance_airport,
            "region": p.region,
            "price": p.price,
            "rating": round(p.rating or 0, 1),
        }

    return jsonify({
        "success": True,
        "properties": [serialize_property(p) for p in properties]
    })

#ADD PROPERTY BY THE USER# Feature quality scoring columns
features_to_clean = [
    "number_of_bedrooms",
    "number_of_bathrooms",
    "living_area",
    "lot_area",
    "number_of_floors",
    "waterfront_present",
    "number_of_views",
    "condition_of_the_house",
    "grade_of_the_house",
    "area_of_the_house(excluding_basement)",
    "area_of_the_basement",
    "living_area_renov",
    "lot_area_renov",
    "number_of_schools_nearby",
    "distance_from_the_airport",
    "house_age"
]
# Ensure model has feature names set
if hasattr(model, 'get_booster'):
    model.get_booster().feature_names = feature_columns

# Feature quality scoring columns - must match feature_columns exactly
features_to_clean = [
    col for col in feature_columns 
    if col not in ['postal_code', 'lattitude', 'longitude', 'renovation_year']
]

#PREDICT A PROPERTY SCORE 
@app.route("/predict", methods=["POST"])
@cross_origin(
    origins=["http://localhost:8080"],
    allow_headers=["Content-Type", "Authorization"],
    supports_credentials=True,
)
def predict():
    try:
        incoming_data = request.get_json()
        print(f"🚀 Incoming Property Data: {incoming_data}")

        # 1. Input Validation
        required_fields = [
            'bedrooms', 'bathrooms', 'living_area', 'lot_area', 'floors',
            'waterfront', 'views', 'condition', 'grade', 'area_house',
            'basement_area', 'living_area_renov', 'lot_area_renov',
            'nearby_schools', 'distance_airport', 'region', 'price',
            'house_age'
        ]

        for field in required_fields:
            if field not in incoming_data:
                return jsonify({"success": False, "message": f"Missing required field: {field}"}), 400

        # 2. Convert region to coordinates
        latitude, longitude, postal_code = region_to_latlon(incoming_data["region"])

        # 3. Handle empty renovation_year
        renovation_year = incoming_data.get("renovation_year", "")
        if renovation_year == '' or renovation_year is None:
            renovation_year = 0
        else:
            renovation_year = float(renovation_year)

        # 4. Prepare features for model prediction
        ml_features = {
            "number_of_bedrooms": int(incoming_data["bedrooms"]),
            "number_of_bathrooms": float(incoming_data["bathrooms"]),
            "living_area": float(incoming_data["living_area"]),
            "lot_area": float(incoming_data["lot_area"]),
            "number_of_floors": int(incoming_data["floors"]),
            "waterfront_present": int(incoming_data["waterfront"]),
            "number_of_views": int(incoming_data["views"]),
            "condition_of_the_house": int(incoming_data["condition"]),
            "grade_of_the_house": int(incoming_data["grade"]),
            "area_of_the_house(excluding_basement)": float(incoming_data["area_house"]),
            "area_of_the_basement": float(incoming_data["basement_area"]),
            "renovation_year": renovation_year,
            "postal_code": int(postal_code),
            "lattitude": float(latitude),
            "longitude": float(longitude),
            "living_area_renov": float(incoming_data["living_area_renov"]),
            "lot_area_renov": float(incoming_data["lot_area_renov"]),
            "number_of_schools_nearby": int(incoming_data["nearby_schools"]),
            "distance_from_the_airport": float(incoming_data["distance_airport"]),
            "house_age": int(incoming_data["house_age"])
        }

        # 5. Create DataFrame in exact order expected by model
        df = pd.DataFrame([ml_features])[feature_columns]

        # 6. Make prediction
        X_scaled = scaler.transform(df)
        predicted_price = model.predict(X_scaled)[0]

        # 7. Calculate Feature Quality Score with enhanced safety
        features_to_score = [
            col for col in feature_columns 
            if col not in ['postal_code', 'lattitude', 'longitude', 'renovation_year']
        ]
        
        # Transform features with clipping
        robust_scaled = robust_scaler.transform(df[features_to_score])
        robust_scaled = np.clip(robust_scaled, -3, 3)  # Prevent extreme values
        
        # Apply sigmoid to ensure proper range
        feature_sum = np.sum(robust_scaled, axis=1)[0]
        sigmoid_score = 1 / (1 + np.exp(-feature_sum))  # Between 0-1
        feature_quality_score = minmax_fq.transform([[sigmoid_score]])[0][0]

        # 8. Calculate Price Score
        percentage_error = abs(predicted_price - incoming_data["price"]) / (predicted_price + 1e-5)
        price_score = (1 - np.log1p(percentage_error))
        price_score = np.clip(price_score, 0.3, 1.0)

        # 9. Calculate Final Rating
        raw_rating = (price_score * 0.75) + (feature_quality_score * 0.25)
        
        # Apply sigmoid transformation for better distribution
        raw_rating = 1 / (1 + np.exp(-(raw_rating - 0.5) * 10))  # Steep sigmoid centered at 0.5
        
        # Apply quantile transformation
        raw_rating_transformed = qt.transform([[raw_rating]])[0][0]
        
        # Scale to final 10-100 range
        rating = minmax_rating.transform([[raw_rating_transformed]])[0][0]

        return jsonify({
            "success": True,
            "message": "Property added successfully",
            "rating": float(rating),
            "predicted_price": float(predicted_price),
            "feature_quality_score": float(feature_quality_score),
            "price_score": float(price_score),
            "raw_rating": float(raw_rating)
        })

    except Exception as e:
        print(f"🔥 Error in add_property: {str(e)}")
        db.session.rollback()
        return jsonify({"success": False, "message": str(e)}), 500

#ADD NEW PROPERTY BY A USER
@app.route("/add-property", methods=["POST"])
@cross_origin(
    origins=["http://localhost:8080"],
    allow_headers=["Content-Type", "Authorization"],
    supports_credentials=True,
)
def add_property():
    try:
        incoming_data = request.get_json()
        print(f"🚀 Incoming Property Data: {incoming_data}")

        # 1. Input Validation
        required_fields = [
            'bedrooms', 'bathrooms', 'living_area', 'lot_area', 'floors',
            'waterfront', 'views', 'condition', 'grade', 'area_house',
            'basement_area', 'living_area_renov', 'lot_area_renov',
            'nearby_schools', 'distance_airport', 'region', 'price',
            'house_age', 'user_id'
        ]

        for field in required_fields:
            if field not in incoming_data:
                return jsonify({"success": False, "message": f"Missing required field: {field}"}), 400

        # 2. Convert region to coordinates
        latitude, longitude, postal_code = region_to_latlon(incoming_data["region"])

        # 3. Handle empty renovation_year
        renovation_year = incoming_data.get("renovation_year", "")
        if renovation_year == '' or renovation_year is None:
            renovation_year = 0
        else:
            renovation_year = float(renovation_year)

        ml_features = {
            "number_of_bedrooms": int(incoming_data["bedrooms"]),
            "number_of_bathrooms": float(incoming_data["bathrooms"]),
            "living_area": float(incoming_data["living_area"]),
            "lot_area": float(incoming_data["lot_area"]),
            "number_of_floors": int(incoming_data["floors"]),
            "waterfront_present": int(incoming_data["waterfront"]),
            "number_of_views": int(incoming_data["views"]),
            "condition_of_the_house": int(incoming_data["condition"]),
            "grade_of_the_house": int(incoming_data["grade"]),
            "area_of_the_house(excluding_basement)": float(incoming_data["area_house"]),
            "area_of_the_basement": float(incoming_data["basement_area"]),
            "renovation_year": renovation_year,
            "postal_code": int(postal_code),
            "lattitude": float(latitude),
            "longitude": float(longitude),
            "living_area_renov": float(incoming_data["living_area_renov"]),
            "lot_area_renov": float(incoming_data["lot_area_renov"]),
            "number_of_schools_nearby": int(incoming_data["nearby_schools"]),
            "distance_from_the_airport": float(incoming_data["distance_airport"]),
            "house_age": int(incoming_data["house_age"])
        }

        # 5. Create DataFrame in exact order expected by model
        df = pd.DataFrame([ml_features])[feature_columns]

        # 6. Make prediction
        X_scaled = scaler.transform(df)
        predicted_price = model.predict(X_scaled)[0]

        # 7. Calculate Feature Quality Score with enhanced safety
        features_to_score = [
            col for col in feature_columns 
            if col not in ['postal_code', 'lattitude', 'longitude', 'renovation_year']
        ]
        
        # Transform features with clipping
        robust_scaled = robust_scaler.transform(df[features_to_score])
        robust_scaled = np.clip(robust_scaled, -3, 3)  # Prevent extreme values
        
        # Apply sigmoid to ensure proper range
        feature_sum = np.sum(robust_scaled, axis=1)[0]
        sigmoid_score = 1 / (1 + np.exp(-feature_sum))  # Between 0-1
        feature_quality_score = minmax_fq.transform([[sigmoid_score]])[0][0]

        # 8. Calculate Price Score
        percentage_error = abs(predicted_price - incoming_data["price"]) / (predicted_price + 1e-5)
        price_score = (1 - np.log1p(percentage_error))
        price_score = np.clip(price_score, 0.3, 1.0)

        # 9. Calculate Final Rating
        raw_rating = (price_score * 0.75) + (feature_quality_score * 0.25)
        
        # Apply sigmoid transformation for better distribution
        raw_rating = 1 / (1 + np.exp(-(raw_rating - 0.5) * 10))  # Steep sigmoid centered at 0.5
        
        # Apply quantile transformation
        raw_rating_transformed = qt.transform([[raw_rating]])[0][0]
        
        # Scale to final 10-100 range
        rating = minmax_rating.transform([[raw_rating_transformed]])[0][0]

        # 10. Save to database
        new_property = Property(
            user_id=int(incoming_data["user_id"]),
            bedrooms=int(incoming_data["bedrooms"]),
            bathrooms=float(incoming_data["bathrooms"]),
            living_area=float(incoming_data["living_area"]),
            lot_area=float(incoming_data["lot_area"]),
            floors=int(incoming_data["floors"]),
            waterfront=bool(incoming_data["waterfront"]),
            views=int(incoming_data["views"]),
            condition=int(incoming_data["condition"]),
            grade=int(incoming_data["grade"]),
            area_house=float(incoming_data["area_house"]),
            basement_area=float(incoming_data["basement_area"]),
            renovation_year=renovation_year,
            postal_code=int(postal_code),
            latitude=float(latitude),
            longitude=float(longitude),
            region=str(incoming_data["region"]),
            living_area_renov=float(incoming_data["living_area_renov"]),
            lot_area_renov=float(incoming_data["lot_area_renov"]),
            nearby_schools=int(incoming_data["nearby_schools"]),
            distance_airport=float(incoming_data["distance_airport"]),
            price=float(incoming_data["price"]),
            house_age=int(incoming_data["house_age"]),
            predicted_price=float(predicted_price),
            feature_quality_score=float(feature_quality_score),
            price_score=float(price_score),
            raw_rating=float(raw_rating),
            rating=float(rating)
        )

        db.session.add(new_property)
        db.session.commit()

        return jsonify({
            "success": True,
            "message": "Property added successfully",
            "rating": float(rating),
            "predicted_price": float(predicted_price),
            "feature_quality_score": float(feature_quality_score),
            "price_score": float(price_score),
            "raw_rating": float(raw_rating)
        })

    except Exception as e:
        print(f"🔥 Error in add_property: {str(e)}")
        db.session.rollback()
        return jsonify({"success": False, "message": str(e)}), 500

def region_to_latlon(region):
    region_mapping = {
        "North-West": ((52.9, 52.95), (-114.6, -114.55), range(122003, 122011)),
        "North-Central": ((52.9, 52.95), (-114.5, -114.45), range(122011, 122019)),
        "North-East": ((52.9, 52.95), (-114.4, -114.35), range(122019, 122027)),
        "Central-West": ((52.75, 52.8), (-114.6, -114.55), range(122027, 122035)),
        "Central-Central": ((52.75, 52.8), (-114.5, -114.45), range(122035, 122043)),
        "Central-East": ((52.75, 52.8), (-114.4, -114.35), range(122043, 122051)),
        "South-West": ((52.6, 52.65), (-114.6, -114.55), range(122051, 122059)),
        "South-Central": ((52.6, 52.65), (-114.5, -114.45), range(122059, 122065)),
        "South-East": ((52.6, 52.65), (-114.4, -114.35), range(122065, 122072))
    }

    if region not in region_mapping:
        raise ValueError(f"Invalid region: {region}")

    lat_range, lon_range, postal_range = region_mapping[region]
    latitude = np.round(np.random.uniform(*lat_range), 5)
    longitude = np.round(np.random.uniform(*lon_range), 5)
    postal_code = np.random.choice(list(postal_range))

    return latitude, longitude, postal_code


#GET ALL THE PROPERTY LISTED BY THE USERS FOR THE ADMIN
@app.route("/ViewUserProperties", methods=["GET"])
@cross_origin(
    origins=["http://localhost:8080"],
    allow_headers=["Content-Type", "Authorization"],
    supports_credentials=True,
)
def get_all_user_properties():
    """
    A dedicated endpoint to fetch all properties NOT listed by the admin (user_id=1).
    """
    try:
        # The query specifically filters to get properties where user_id is not 1
        user_properties = Property.query.filter(Property.user_id != 1).order_by(Property.id.desc()).all()
        
        # Manually build the list of dictionaries, just like your other endpoint
        result = []
        for prop in user_properties:
            result.append({
                "id": prop.id,
                "user_id": prop.user_id, # Include user_id to see who listed it
                "bedrooms": prop.bedrooms,
                "bathrooms": prop.bathrooms,
                "living_area": prop.living_area,
                "lot_area": prop.lot_area,
                "floors": prop.floors,
                "waterfront": prop.waterfront,
                "views": prop.views,
                "condition": prop.condition,
                "grade": prop.grade,
                "area_house": prop.area_house,
                "basement_area": prop.basement_area,
                "renovation_year": prop.renovation_year,
                "postal_code": prop.postal_code,
                "latitude": prop.latitude,
                "longitude": prop.longitude,
                "region": prop.region,
                "living_area_renov": prop.living_area_renov,
                "lot_area_renov": prop.lot_area_renov,
                "nearby_schools": prop.nearby_schools,
                "distance_airport": prop.distance_airport,
                "house_age": prop.house_age,
                "price": prop.price,
                "predicted_price": prop.predicted_price,
                "feature_quality_score": prop.feature_quality_score,
                "price_score": prop.price_score,
                "raw_rating": prop.raw_rating,
                "rating": prop.rating,
            })
            
        return jsonify({"success": True, "properties": result})

    except Exception as e:
        print("Error fetching all user properties:", e)
        return jsonify({"success": False, "message": "Server error", "error": str(e)}), 500


#GET THE ALREADY LISTED PROPERTIES OF THE USER
@app.route("/user-properties/<int:user_id>", methods=["GET"])
@cross_origin(
    origins=["http://localhost:8080"],
    allow_headers=["Content-Type", "Authorization"],
    supports_credentials=True,
)
def get_user_properties(user_id):
    try:
        properties = Property.query.filter_by(user_id=user_id).all()
        result = []
        for prop in properties:
            result.append({
                "id": prop.id,
                "bedrooms": prop.bedrooms,
                "bathrooms": prop.bathrooms,
                "living_area": prop.living_area,
                "lot_area": prop.lot_area,
                "floors": prop.floors,
                "waterfront": prop.waterfront,
                "views": prop.views,
                "condition": prop.condition,
                "grade": prop.grade,
                "area_house": prop.area_house,
                "basement_area": prop.basement_area,
                "renovation_year": prop.renovation_year,
                "postal_code": prop.postal_code,
                "latitude": prop.latitude,
                "longitude": prop.longitude,
                "region": prop.region,
                "living_area_renov": prop.living_area_renov,
                "lot_area_renov": prop.lot_area_renov,
                "nearby_schools": prop.nearby_schools,
                "distance_airport": prop.distance_airport,
                "house_age":prop.house_age,
                "price": prop.price,
                "predicted_price": prop.predicted_price,
                "feature_quality_score": prop.feature_quality_score,
                "price_score": prop.price_score,
                "raw_rating": prop.raw_rating,
                "rating": prop.rating,
            })
        return jsonify({"success": True, "properties": result})
    except Exception as e:
        print("Error fetching user properties:", e)
        return jsonify({"success": False, "message": "Server error", "error": str(e)}), 500


#EDIT ALREADY LISTED PROPERTIES OF THE USER
@app.route("/edit-property/<int:property_id>", methods=["PUT"])
@cross_origin(
    origins=["http://localhost:8080"],
    allow_headers=["Content-Type", "Authorization"],
    supports_credentials=True,
)
def edit_property(property_id):
    try:
       
        property_to_update = Property.query.get(property_id)
        if not property_to_update:
            return jsonify({"success": False, "message": "Property not found"}), 404

        incoming_data = request.get_json()
        print(f"🚀 Incoming Property Update Data: {incoming_data}")
        print(f"📌 Editing Property ID: {property_id}")

        required_fields = [
            'bedrooms', 'bathrooms', 'living_area', 'lot_area', 'floors',
            'waterfront', 'views', 'condition', 'grade', 'area_house',
            'basement_area', 'living_area_renov', 'lot_area_renov',
            'nearby_schools', 'distance_airport', 'region', 'price',
            'house_age'
        ]
        for field in required_fields:
            if field not in incoming_data:
                return jsonify({"success": False, "message": f"Missing required field: {field}"}), 400

        latitude, longitude, postal_code = region_to_latlon(incoming_data["region"])

        renovation_year = incoming_data.get("renovation_year", "")
        if renovation_year == '' or renovation_year is None:
            renovation_year = 0
        else:
            renovation_year = float(renovation_year)

        try:
            ml_features = {
                "number_of_bedrooms": int(incoming_data["bedrooms"]),
                "number_of_bathrooms": float(incoming_data["bathrooms"]),
                "living_area": float(incoming_data["living_area"]),
                "lot_area": float(incoming_data["lot_area"]),
                "number_of_floors": int(incoming_data["floors"]),
                "waterfront_present": int(incoming_data["waterfront"]),
                "number_of_views": int(incoming_data["views"]),
                "condition_of_the_house": int(incoming_data["condition"]),
                "grade_of_the_house": int(incoming_data["grade"]),
                "area_of_the_house(excluding_basement)": float(incoming_data["area_house"]),
                "area_of_the_basement": float(incoming_data["basement_area"]),
                "renovation_year": renovation_year,
                "postal_code": int(postal_code),
                "lattitude": float(latitude),
                "longitude": float(longitude),
                "living_area_renov": float(incoming_data["living_area_renov"]),
                "lot_area_renov": float(incoming_data["lot_area_renov"]),
                "number_of_schools_nearby": int(incoming_data["nearby_schools"]),
                "distance_from_the_airport": float(incoming_data["distance_airport"]),
                "house_age": int(incoming_data["house_age"])
            }

            df = pd.DataFrame([ml_features])[feature_columns]
            X_scaled = scaler.transform(df)
            predicted_price = model.predict(X_scaled)[0]

            features_to_score = [col for col in feature_columns if col not in ['postal_code', 'lattitude', 'longitude', 'renovation_year']]
            robust_scaled = robust_scaler.transform(df[features_to_score])
            robust_scaled = np.clip(robust_scaled, -3, 3)
            feature_sum = np.sum(robust_scaled, axis=1)[0]
            sigmoid_score = 1 / (1 + np.exp(-feature_sum))
            feature_quality_score = minmax_fq.transform([[sigmoid_score]])[0][0]

            percentage_error = abs(predicted_price - float(incoming_data["price"])) / (predicted_price + 1e-5)
            price_score = np.clip(1 - np.log1p(percentage_error), 0.3, 1.0)

            raw_rating = (price_score * 0.75) + (feature_quality_score * 0.25)
            raw_rating = 1 / (1 + np.exp(-(raw_rating - 0.5) * 10))
            raw_rating_transformed = qt.transform([[raw_rating]])[0][0]
            rating = minmax_rating.transform([[raw_rating_transformed]])[0][0]

            property_to_update.bedrooms = int(incoming_data["bedrooms"])
            property_to_update.bathrooms = float(incoming_data["bathrooms"])
            property_to_update.living_area = float(incoming_data["living_area"])
            property_to_update.lot_area = float(incoming_data["lot_area"])
            property_to_update.floors = int(incoming_data["floors"])
            property_to_update.waterfront = bool(incoming_data["waterfront"])
            property_to_update.views = int(incoming_data["views"])
            property_to_update.condition = int(incoming_data["condition"])
            property_to_update.grade = int(incoming_data["grade"])
            property_to_update.area_house = float(incoming_data["area_house"])
            property_to_update.basement_area = float(incoming_data["basement_area"])
            property_to_update.living_area_renov = float(incoming_data["living_area_renov"])
            property_to_update.lot_area_renov = float(incoming_data["lot_area_renov"])
            property_to_update.nearby_schools = int(incoming_data["nearby_schools"])
            property_to_update.distance_airport = float(incoming_data["distance_airport"])
            property_to_update.price = float(incoming_data["price"])
            property_to_update.house_age = int(incoming_data["house_age"])
            property_to_update.renovation_year = renovation_year
            property_to_update.postal_code = int(postal_code)
            property_to_update.latitude = float(latitude)
            property_to_update.longitude = float(longitude)
            property_to_update.region = str(incoming_data["region"])
            property_to_update.predicted_price = float(predicted_price)
            property_to_update.feature_quality_score = float(feature_quality_score)
            property_to_update.price_score = float(price_score)
            property_to_update.raw_rating = float(raw_rating)
            property_to_update.rating = float(rating)

            db.session.commit()

            return jsonify({
                "success": True,
                "message": "Property updated successfully",
                "rating": float(rating),
                "predicted_price": float(predicted_price),
                "feature_quality_score": float(feature_quality_score),
                "price_score": float(price_score),
                "raw_rating": float(raw_rating)
            })

        except Exception as e:
            db.session.rollback()
            print(f"🔥 Error during processing: {str(e)}")
            return jsonify({"success": False, "message": str(e)}), 500

    except Exception as e:
        print(f"🔥 Unexpected error: {str(e)}")
        return jsonify({"success": False, "message": "Internal server error"}), 500


#DELETE THE PROPERTY LISTED BY THE USER
@app.route("/delete-property/<int:property_id>", methods=["DELETE"])
@cross_origin(
    origins=["http://localhost:8080"],
    allow_headers=["Content-Type", "Authorization"],
    supports_credentials=True,
)
def delete_property(property_id):
    try:
        if "user_id" not in session:
            return jsonify({"success": False, "message": "Not authenticated"}), 401
        logged_in_user_id = session["user_id"]

        # MODIFIED: Find property by ID first, then check permission
        property_to_delete = Property.query.get(property_id)

        if not property_to_delete:
            return jsonify({"success": False, "message": "Property not found"}), 404
        
        # ADDED: Authorization Check
        # Allow action if user is the owner OR is the admin (user_id = 1)
        if property_to_delete.user_id != logged_in_user_id and logged_in_user_id != 1:
            # This check is now separate from the query, allowing admin override
            return jsonify({"success": False, "message": "Property not found or you don't have permission"}), 403

        db.session.delete(property_to_delete)
        db.session.commit()

        return jsonify({"success": True, "message": "Property deleted successfully"})

    except Exception as e:
        print(f"🔥 Error in delete_property: {str(e)}")
        db.session.rollback()
        return jsonify({"success": False, "message": str(e)}), 500
    

#TO GET THE ANALYTICS FOR THE ADMIN
@app.route("/analytics-data", methods=["GET"])
@cross_origin(
    origins=["http://localhost:8080"],
    allow_headers=["Content-Type", "Authorization"],
    supports_credentials=True,
)
def get_analytics_data():
    """
    Gathers property-focused analytics for the admin dashboard, including 12 metrics.
    """
    try:
        # 1. Key Metric
        total_properties = db.session.query(func.count(Property.id)).scalar() or 0

        # 2. Properties by Region
        properties_by_region_query = db.session.query(Property.region, func.count(Property.id).label('c')).group_by(Property.region).order_by(desc('c')).all()
        properties_by_region = [{"region": r, "count": c} for r, c in properties_by_region_query]

        # 3. Average Price and Rating by Region
        region_stats_query = db.session.query(Property.region, func.avg(Property.price).label('p'), func.avg(Property.rating).label('r')).group_by(Property.region).all()
        avg_price_by_region = [{"region": r, "avg_price": round(p, 2) if p else 0} for r, p, _ in region_stats_query]
        avg_rating_by_region = [{"region": r, "avg_rating": round(rt, 1) if rt else 0} for r, _, rt in region_stats_query]

        # 4. Average Price of Top 5 Properties by Region
        top_ranked_subquery = db.session.query(
            Property.region, Property.price,
            func.row_number().over(partition_by=Property.region, order_by=Property.price.desc()).label('rank')
        ).subquery()
        avg_top_5_price_query = db.session.query(
            top_ranked_subquery.c.region, func.avg(top_ranked_subquery.c.price).label('avg_top_price')
        ).filter(top_ranked_subquery.c.rank <= 5).group_by(top_ranked_subquery.c.region).order_by(desc('avg_top_price')).all()
        avg_top_5_price_by_region = [{"region": r, "avg_top_price": round(p, 2) if p else 0} for r, p in avg_top_5_price_query]

        # 5. Average Price of Bottom 5 Properties by Region
        bottom_ranked_subquery = db.session.query(
            Property.region, Property.price,
            func.row_number().over(partition_by=Property.region, order_by=Property.price.asc()).label('rank')
        ).subquery()
        avg_bottom_5_price_query = db.session.query(
            bottom_ranked_subquery.c.region, func.avg(bottom_ranked_subquery.c.price).label('avg_bottom_price')
        ).filter(bottom_ranked_subquery.c.rank <= 5).group_by(bottom_ranked_subquery.c.region).order_by(desc('avg_bottom_price')).all()
        avg_bottom_5_price_by_region = [{"region": r, "avg_bottom_price": round(p, 2) if p else 0} for r, p in avg_bottom_5_price_query]

        # 6. Average Price by Number of Bedrooms
        avg_price_by_bedrooms_query = db.session.query(Property.bedrooms, func.avg(Property.price).label('avg_price')).group_by(Property.bedrooms).order_by(Property.bedrooms).all()
        avg_price_by_bedrooms = [{"bedrooms": f"{b} BR", "avg_price": round(p, 2) if p else 0} for b, p in avg_price_by_bedrooms_query]

        # 7. Price Distribution (Histogram)
        price_bins = case(
            (Property.price < 300000, "< $300k"),
            (Property.price < 400000, "$300k-$400k"), (Property.price < 500000, "$400k-$500k"),
            (Property.price < 600000, "$500k-$600k"), else_="> $600k"
        ).label("price_bin")
        price_dist_query = db.session.query(price_bins, func.count(Property.id).label('c')).group_by("price_bin").order_by(price_bins).all()
        price_distribution = [{"bin": b, "count": c} for b, c in price_dist_query]

        # 8. Properties by Grade
        grade_dist_query = db.session.query(Property.grade, func.count(Property.id).label('c')).group_by(Property.grade).order_by(Property.grade).all()
        properties_by_grade = [{"grade": f"Grade {g}", "count": c} for g, c in grade_dist_query]

        # 9. Average Price by Rating Tiers
        rating_bins = case(
            (Property.rating < 20, "10-20"), (Property.rating < 30, "20-30"), (Property.rating < 40, "30-40"),
            (Property.rating < 50, "40-50"), (Property.rating < 60, "50-60"), (Property.rating < 70, "60-70"),
            (Property.rating < 80, "70-80"), (Property.rating < 90, "80-90"), else_="90-100"
        ).label("rating_bin")
        avg_price_by_rating_query = db.session.query(rating_bins, func.avg(Property.price).label('avg_price')).group_by("rating_bin").order_by("rating_bin").all()
        avg_price_by_rating = [{"tier": t, "avg_price": round(p, 2) if p else 0} for t, p in avg_price_by_rating_query]
        
        # 10. Average Price by Grade
        avg_price_by_grade_query = db.session.query(
            Property.grade, func.avg(Property.price).label('avg_price')
        ).group_by(Property.grade).order_by(Property.grade).all()
        avg_price_by_grade = [{"grade": f"Grade {g}", "avg_price": round(p, 2) if p else 0} for g, p in avg_price_by_grade_query]
        
        # 11. NEW: Properties by Condition
        properties_by_condition_query = db.session.query(Property.condition, func.count(Property.id).label('c')).group_by(Property.condition).order_by(Property.condition).all()
        properties_by_condition = [{"condition": f"Condition {c}", "count": count} for c, count in properties_by_condition_query]

        # 12. NEW: Average Price by Condition
        avg_price_by_condition_query = db.session.query(
            Property.condition, func.avg(Property.price).label('avg_price')
        ).group_by(Property.condition).order_by(Property.condition).all()
        avg_price_by_condition = [{"condition": f"Condition {c}", "avg_price": round(p, 2) if p else 0} for c, p in avg_price_by_condition_query]


        analytics_data = {
            "success": True,
            "key_metrics": {"total_properties": total_properties},
            "properties_by_region": properties_by_region,
            "avg_price_by_region": avg_price_by_region,
            "avg_rating_by_region": avg_rating_by_region,
            "avg_top_5_price_by_region": avg_top_5_price_by_region,
            "avg_bottom_5_price_by_region": avg_bottom_5_price_by_region,
            "avg_price_by_bedrooms": avg_price_by_bedrooms,
            "price_distribution": price_distribution,
            "properties_by_grade": properties_by_grade,
            "avg_price_by_rating": avg_price_by_rating,
            "avg_price_by_grade": avg_price_by_grade,
            "properties_by_condition": properties_by_condition, # Added
            "avg_price_by_condition": avg_price_by_condition, # Added
        }
        
        return jsonify(analytics_data)

    except Exception as e:
        print(f"🔥 FATAL Error in get_analytics_data: {str(e)}")
        traceback.print_exc()
        return jsonify({"success": False, "message": "An internal server error occurred."}), 500






# VIEW ALL USER DETAILS (FOR ADMIN DASHBOARD)
@app.route("/ViewUsers", methods=["GET"])
@cross_origin(
    origins=["http://localhost:8080"],
    allow_headers=["Content-Type", "Authorization"],
    supports_credentials=True,
)
def view_all_users():
  
    try:
        

        # 2. Fetch all users except the admin
        users = User.query.filter(User.id != 1).order_by(User.id).all()

        if not users:
            return jsonify([]) # Return an empty list if no other users exist

        user_details_list = []
        # 3. Iterate through each user to gather their details and stats
        for index, user in enumerate(users):
            # Get the number of properties this user has listed
            properties_listed_count = Property.query.filter_by(user_id=user.id).count()

            # Calculate the average rating of their listed properties
            avg_rating_query = db.session.query(
                func.avg(Property.rating)
            ).filter(Property.user_id == user.id).scalar()
            
            # Handle case where user has no properties (avg_rating is None)
            average_rating = float(avg_rating_query) if avg_rating_query is not None else 0

            # Get the number of bookmarks this user has
            bookmarks_count = UserBookmark.query.filter_by(user_id=user.id).count()
            
            user_data = {
                "sl_no": index + 1,
                "user_id": user.id,
                "username": user.username,
                "email": user.email,
                "password": user.password,  # IMPORTANT: Never send real passwords to the frontend
                "properties_listed": properties_listed_count,
                "average_rating": round(average_rating, 2),
                "bookmarks_count": bookmarks_count,
            }
            user_details_list.append(user_data)

        # 4. Return the complete list as JSON
        return jsonify(user_details_list)

    except Exception as e:
        print(f"🔥 Error in view_all_users: {str(e)}")
        # In case of an error, return a generic server error message
        return jsonify({"success": False, "message": "Internal server error"}), 500



#================================#
#      EDIT/UPDATE A USER        #
#================================#
@app.route("/edit-user/<int:user_id>", methods=["PUT"])
@cross_origin(
    origins=["http://localhost:8080"],
    allow_headers=["Content-Type", "Authorization"],
    supports_credentials=True,
)
def update_user(user_id):
    """
    Handles admin requests to update a user's details.
    Saves a plain-text password directly to the database.
    WARNING: This endpoint lacks authorization checks and does not hash passwords,
    which is a major security risk.
    """
    try:
        # 1. Find the user to update in the database
        user_to_update = User.query.get(user_id)
        if not user_to_update:
            return jsonify({"success": False, "message": "User not found"}), 404

        data = request.get_json()

        # 2. Update username and email
        user_to_update.username = data['name']
        user_to_update.email = data['email']

        # 3. Save the incoming plain-text password directly without hashing
        # SECURITY WARNING: Storing plain-text passwords is highly insecure.
        user_to_update.password = data['password']

        # 4. Commit the changes to the database
        db.session.commit()
        return jsonify({"success": True, "message": "User updated successfully"})

    except Exception as e:
        db.session.rollback()
        print(f"🔥 Error in update_user: {str(e)}")
        return jsonify({"success": False, "message": "Internal server error"}), 500


#================================#
#         DELETE A USER          #
#================================#
@app.route("/delete-user/<int:user_id>", methods=["DELETE"])
@cross_origin(
    origins=["http://localhost:8080"],
    allow_headers=["Content-Type", "Authorization"],
    supports_credentials=True,
)
def delete_user(user_id):
    """
    Handles admin requests to delete a user and all their associated data.
    WARNING: This endpoint lacks authorization checks, meaning anyone can
    call it to delete a user if they know the user's ID.
    """
    try:
        # 1. Safety check: Prevent the primary admin (user_id=1) from being deleted
        if user_id == 1:
            return jsonify({"success": False, "message": "Cannot delete the primary admin account."}), 403

        # 2. Find the user to delete
        user_to_delete = User.query.get(user_id)
        if not user_to_delete:
            return jsonify({"success": False, "message": "User not found"}), 404

        # 3. Delete associated data first to maintain database integrity
        UserBookmark.query.filter_by(user_id=user_id).delete()
        Property.query.filter_by(user_id=user_id).delete()

        # 4. Now, delete the user itself
        db.session.delete(user_to_delete)
        
        # 5. Commit the entire transaction
        db.session.commit()
        return jsonify({"success": True, "message": "User and all associated data deleted successfully."})

    except Exception as e:
        db.session.rollback()
        print(f"🔥 Error in delete_user: {str(e)}")
        return jsonify({"success": False, "message": "Server error during user deletion."}), 500
    



# GET ALL USER BOOKMARKS (FOR ADMIN NOTIFICATION/ACTIVITY PAGE)
@app.route("/all-bookmarks", methods=["GET"])

@cross_origin(
    origins=["http://localhost:8080"],
    allow_headers=["Content-Type", "Authorization"],
    supports_credentials=True,
)
def get_all_bookmarks():
    try:
        # UPDATED: Join UserBookmark with User to access username and filter out the admin.
        # 1. Join the tables on the user ID.
        # 2. Filter the results to exclude the admin (user.id != 1).
        # 3. Order by timestamp to get the most recent bookmarks first.
        all_bookmarks_with_users = (
            db.session.query(UserBookmark, User)
            .join(User, UserBookmark.user_id == User.id)
            .filter(User.id != 1)
            .order_by(UserBookmark.timestamp.desc())
            .all()
        )

        if not all_bookmarks_with_users:
            return jsonify([])

        bookmarks_list = []
        # UPDATED: Loop through tuples of (bookmark, user)
        for bookmark, user in all_bookmarks_with_users:
            bookmark_data = {
                "id": bookmark.id,
                "userId": bookmark.user_id,
                "username": user.username,  # ✅ ADDED: Include the username
                "propertyId": bookmark.property_id,
                "rating": bookmark.property.rating if bookmark.property else 0,
                "createdAt": bookmark.timestamp,
            }
            bookmarks_list.append(bookmark_data)

        return jsonify(bookmarks_list)

    except Exception as e:
        print(f"🔥 Error in get_all_bookmarks: {str(e)}")
        return jsonify({"success": False, "message": "Internal server error"}), 500


# DELETE A SPECIFIC BOOKMARK (FOR ADMIN ACTION)
@app.route("/delete-bookmark/<int:bookmark_id>", methods=["DELETE"])
@cross_origin(
    origins=["http://localhost:8080"],
    allow_headers=["Content-Type", "Authorization"],
    supports_credentials=True,
)
def delete_bookmark_by_id(bookmark_id):
    try:
        bookmark = UserBookmark.query.get(bookmark_id)

        if not bookmark:
            return jsonify({"success": False, "message": "Bookmark not found"}), 404

        db.session.delete(bookmark)
        db.session.commit()

        return jsonify({"success": True, "message": f"Bookmark ID {bookmark_id} deleted successfully"})

    except Exception as e:
        print(f"🔥 Error in delete_bookmark_by_id: {str(e)}")
        return jsonify({"success": False, "message": "Internal server error"}), 500





@app.route("/send-notification/<int:bookmark_id>", methods=["POST"])
@cross_origin(
    origins=["http://localhost:8080"],
    allow_headers=["Content-Type", "Authorization"],
    supports_credentials=True,
)
def send_bookmark_notification(bookmark_id):
    try:
        # --- Find the specific bookmark, user, and property ---
        bookmark = UserBookmark.query.get(bookmark_id)
        if not bookmark:
            return jsonify({"success": False, "message": "Bookmark not found"}), 404

        user = User.query.get(bookmark.user_id)
        prop = Property.query.get(bookmark.property_id)

        if not user or not prop:
            return jsonify({"success": False, "message": "Associated user or property not found"}), 404

        # --- Create the detailed HTML body for the specific property ---
        exclude_fields = {'id', 'user_id', 'user', 'predicted_price', 'feature_quality_score', 'price_score', 'raw_rating'}
        details_html = "<table border='1' cellpadding='5' cellspacing='0' style='border-collapse: collapse;'>"
        details_html += "<tr><th colspan='2' style='background-color:#f2f2f2;'>Property Details</th></tr>"
        for key, value in prop.__dict__.items():
            if key.startswith('_') or key in exclude_fields:
                continue
            display_key = key.replace('_', ' ').title()
            if isinstance(value, bool):
                value = "Yes" if value else "No"
            details_html += f"<tr><td><strong>{display_key}</strong></td><td>{value}</td></tr>"
        details_html += "</table>"
        
        # UPDATED: The email text is now more specific.
        html_body = f"""
        <html><head><style>body {{ font-family: sans-serif; }} table {{ width: 100%; max-width: 600px; }}</style></head>
        <body>
            <h2>Hello {user.username},</h2>
            <p>This is a friendly reminder about a property you bookmarked on RentOMeter. The details are also attached as a CSV file for your convenience.</p><br>
            {details_html}<br>
            <p>Thank you for using RentOMeter!</p>
        </body></html>
        """

        # --- UPDATED: Logic to create CSV for only THIS property ---
        output = io.StringIO()
        writer = csv.writer(output)

        # Dynamically create headers that match the HTML table
        mapper = inspect(Property)
        csv_column_keys = [c.key for c in mapper.columns if c.key not in exclude_fields]
        csv_header_row = [key.replace('_', ' ').title() for key in csv_column_keys]
        writer.writerow(csv_header_row)

        # Create a single data row for the specific property
        data_row = []
        for key in csv_column_keys:
            value = getattr(prop, key)
            if isinstance(value, bool):
                value = "Yes" if value else "No"
            data_row.append(value)
        writer.writerow(data_row)
        
        csv_data = output.getvalue()
        # --- End of updated CSV logic ---
        
        # --- Construct and send the final email ---
        msg = MIMEMultipart()
        # UPDATED: More specific subject line
        msg['Subject'] = f"RentOMeter Reminder: Property ID {prop.id}"
        msg['From'] = 'contact@rentometer.com'
        msg['To'] = user.email
        
        msg.attach(MIMEText(html_body, 'html'))
        
        attachment = MIMEApplication(csv_data.encode(), _subtype='csv')
        # UPDATED: More specific filename
        attachment.add_header('Content-Disposition', 'attachment', filename=f'property_{prop.id}_details.csv')
        msg.attach(attachment)
        
        with smtplib.SMTP('localhost', 1025) as server:
            server.sendmail(msg['From'], [msg['To']], msg.as_string())

        return jsonify({"success": True, "message": f"Detailed notification for property {prop.id} sent to {user.email}"})

    except Exception as e:
        print(f"🔥 Error in send_bookmark_notification: {str(e)}")
        return jsonify({"success": False, "message": "Failed to send email"}), 500




@app.route("/send-all-notifications", methods=["POST"])

@cross_origin(
    origins=["http://localhost:8080"],
    allow_headers=["Content-Type", "Authorization"],
    supports_credentials=True,
)
def send_all_notifications():
    try:
        # 1. Find all unique user IDs. This query already excludes the admin (user_id != 1).
        distinct_user_ids = db.session.query(UserBookmark.user_id).distinct().filter(UserBookmark.user_id != 1).all()
        
        if not distinct_user_ids:
            return jsonify({"success": True, "message": "No users with bookmarks to notify."})

        # --- UPDATED: Dynamically generate CSV headers once ---
        exclude_fields = {'id', 'user_id', 'user', 'predicted_price', 'feature_quality_score', 'price_score', 'raw_rating'}
        # Use SQLAlchemy's inspect feature to get all column names from the Property model
        mapper = inspect(Property)
        # Get a list of the raw column keys to include (e.g., 'living_area')
        csv_column_keys = [c.key for c in mapper.columns if c.key not in exclude_fields]
        # Create a user-friendly header row (e.g., 'Living Area')
        csv_header_row = [key.replace('_', ' ').title() for key in csv_column_keys]


        # For efficiency, connect to the SMTP server once
        with smtplib.SMTP('localhost', 1025) as server:
            sent_count = 0
            for user_id_tuple in distinct_user_ids:
                user_id = user_id_tuple[0]
                user = User.query.get(user_id)
                if not user: continue

                user_bookmarks = UserBookmark.query.filter_by(user_id=user_id).all()
                bookmark_count = len(user_bookmarks)

                # a) Build the consolidated HTML body (no changes here)
                all_details_html = ""
                for bm in user_bookmarks:
                    prop = bm.property
                    if not prop: continue
                    all_details_html += f"<h4>Property ID: {prop.id} (Rating: {prop.rating} ★)</h4>"
                    all_details_html += "<table border='1' cellpadding='5' cellspacing='0' style='border-collapse: collapse; margin-bottom: 20px;'>"
                    for key, value in prop.__dict__.items():
                        if key.startswith('_') or key in exclude_fields: continue
                        display_key = key.replace('_', ' ').title()
                        if isinstance(value, bool): value = "Yes" if value else "No"
                        all_details_html += f"<tr><td style='width: 150px;'><strong>{display_key}</strong></td><td>{value}</td></tr>"
                    all_details_html += "</table>"

                html_body = f"""
                <html><head><style>body {{ font-family: sans-serif; }} table {{ width: 100%; max-width: 600px; }}</style></head>
                <body>
                    <h2>Hello {user.username},</h2>
                    <p>This is your summary from RentOMeter. You currently have <strong>{bookmark_count} bookmarked properties</strong>. A full list is also attached as a CSV file.</p><br>
                    {all_details_html}
                    <p>Thank you for using RentOMeter!</p>
                </body></html>
                """

                # b) UPDATED: Build the consolidated CSV attachment dynamically
                output = io.StringIO()
                writer = csv.writer(output)
                # Write the dynamic header row
                writer.writerow(csv_header_row)
                # Write data rows
                for bm in user_bookmarks:
                    if bm.property:
                        p = bm.property
                        # Create a list of values in the same order as the headers
                        data_row = []
                        for key in csv_column_keys:
                            value = getattr(p, key)
                            if isinstance(value, bool):
                                value = "Yes" if value else "No"
                            data_row.append(value)
                        writer.writerow(data_row)
                csv_data = output.getvalue()
                
                # 5. Construct and send the email (no changes here)
                msg = MIMEMultipart()
                msg['Subject'] = f"Your RentOMeter Summary: {bookmark_count} Bookmarked Properties"
                msg['From'] = 'contact@rentometer.com'
                msg['To'] = user.email
                msg.attach(MIMEText(html_body, 'html'))
                attachment = MIMEApplication(csv_data.encode(), _subtype='csv')
                attachment.add_header('Content-Disposition', 'attachment', filename='my_full_bookmark_list.csv')
                msg.attach(attachment)

                server.sendmail(msg['From'], [msg['To']], msg.as_string())
                sent_count += 1

        return jsonify({"success": True, "message": f"Notifications sent to {sent_count} users."})

    except Exception as e:
        print(f"🔥 Error in send_all_notifications: {str(e)}")
        return jsonify({"success": False, "message": "A critical error occurred during the bulk send process."}), 500


if __name__ == "__main__":
    with app.app_context():
        db.create_all()

        # Add roles first
        roles_data = ["USER", "ADMIN"]
        for role_name in roles_data:
            if not Role.query.filter_by(name=role_name).first():
                db.session.add(Role(name=role_name))

        db.session.commit()  # Commit roles first to ensure their IDs exist

        # Admin setup AFTER roles exist
        admin_user = User.query.filter_by(username="admin").first()
        admin_role = Role.query.filter_by(name="ADMIN").first()
        if admin_user:
            admin_user.password = "1"
            admin_user.role_id = admin_role.id
            admin_user.status = True
        else:
            admin_user = User(
                username="admin",
                email="1@1.com",  # Make sure this is NOT None
                password="1",
                role_id=admin_role.id,
                status=True,
            )
            db.session.add(admin_user)

        try:
            db.session.commit()
            print("Roles and admin user added successfully.")
        except IntegrityError as e:
            db.session.rollback()
            print(f"Error: {e}")

    app.run(debug=True)
