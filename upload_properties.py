import pandas as pd
from main import app, db
from models import Property

# Load the updated CSV file
df = pd.read_csv("src/assets/rentometer_predictions_with_rating.csv")

# Drop unused columns (if they exist)
df = df.drop(columns=["id", "Date"], errors="ignore")

df.rename(columns={
    "number_of_bedrooms": "bedrooms",
    "number_of_bathrooms": "bathrooms",
    "living_area": "living_area",
    "lot_area": "lot_area",
    "number_of_floors": "floors",
    "waterfront_present": "waterfront",
    "number_of_views": "views",
    "condition_of_the_house": "condition",
    "grade_of_the_house": "grade",
    "area_of_the_house(excluding_basement)": "area_house",
    "area_of_the_basement": "basement_area",
    "renovation_year": "renovation_year",
    "postal_code": "postal_code",
    "lattitude": "latitude",
    "longitude": "longitude",
    "region": "region",
    "living_area_renov": "living_area_renov",
    "lot_area_renov": "lot_area_renov",
    "number_of_schools_nearby": "nearby_schools",
    "distance_from_the_airport": "distance_airport",
    "price": "price",
    "house_age": "house_age",
    "predicted_price": "predicted_price",
    "feature_quality_score": "feature_quality_score",
    "price_score": "price_score",
    "rating": "rating",
    "rating_raw": "raw_rating"
}, inplace=True)

# ✅ Convert after renaming
df["waterfront"] = df["waterfront"].astype(bool)

# ✅ Add user_id column
df["user_id"] = 1

# Insert into the database
with app.app_context():
    for _, row in df.iterrows():
        prop = Property(**row.to_dict())
        db.session.add(prop)
    db.session.commit()

print("✅ All properties inserted into the database successfully.")
