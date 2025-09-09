import pandas as pd
import numpy as np
import joblib
from sklearn.preprocessing import RobustScaler, MinMaxScaler, QuantileTransformer

def region_to_latlon(region):
    """Convert region name to random coordinates within that region's range"""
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

def assign_region(row):
    """Assign region based on coordinates and postal code"""
    try:
        lat, lon, postal = row['Lattitude'], row['longitude'], row['postal_code']
    except KeyError:
        return "Unknown"
    
    # Check each region's boundaries
    for region, ((lat_min, lat_max), (lon_min, lon_max), postal_range) in region_mapping.items():
        if (lat_min <= lat <= lat_max and 
            lon_min <= lon <= lon_max and 
            postal in postal_range):
            return region
    return "Unknown"

# Load data and drop unnecessary columns
df = pd.read_csv("src/assets/rentormeter_data.csv")
df.drop(columns=["id", "date"], inplace=True, errors="ignore")

# Standardize column names (handle case variations)
df.columns = df.columns.str.lower().str.replace(' ', '_')

# Create region mapping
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

# Assign regions
if 'region' not in df.columns:
    df['region'] = df.apply(assign_region, axis=1)
    
    # For unknown regions, generate random coordinates within a region
    unknown_mask = df['region'] == "Unknown"
    if unknown_mask.any():
        print(f"Assigning random regions to {unknown_mask.sum()} properties")
        for idx in df[unknown_mask].index:
            random_region = np.random.choice(list(region_mapping.keys()))
            lat, lon, postal = region_to_latlon(random_region)
            df.at[idx, 'lattitude'] = lat
            df.at[idx, 'longitude'] = lon
            df.at[idx, 'postal_code'] = postal
            df.at[idx, 'region'] = random_region

# Handle house age calculation - check for different column name variations
year_col = None
for col in ['built_year', 'year_built', 'construction_year', 'year']:
    if col in df.columns:
        year_col = col
        break

if year_col:
    df["house_age"] = 2025 - df[year_col]
    df.drop(columns=[year_col], inplace=True)
else:
    print("Warning: No construction year column found. Setting default house age of 20 years.")
    df["house_age"] = 20  # Default value

# Load model artifacts
try:
    model = joblib.load("src/assets/XGBoost_model.pkl")
    scaler = joblib.load("src/assets/scaler.pkl") 
    feature_columns = joblib.load("src/assets/feature_columns.pkl")
except Exception as e:
    raise ValueError(f"Error loading model artifacts: {str(e)}")

# Remove outliers using IQR only for numerical columns
for feature in feature_columns:
    if feature in df.columns and pd.api.types.is_numeric_dtype(df[feature]):
        Q1, Q3 = df[feature].quantile([0.25, 0.75])
        IQR = Q3 - Q1
        df = df[(df[feature] >= Q1 - 1.5*IQR) & (df[feature] <= Q3 + 1.5*IQR)]

# Check for missing features and fill with median if numeric
for feature in feature_columns:
    if feature not in df.columns:
        if feature in ['lattitude', 'longitude', 'postal_code']:
            raise ValueError(f"Required geo feature missing: {feature}")
        else:
            print(f"Warning: {feature} not found in data. Filling with median.")
            df[feature] = df[feature_columns].median()[0]  # Fill with median of first numeric column

# Make predictions
X = df[feature_columns]
df["predicted_price"] = model.predict(scaler.transform(X))

# Calculate feature quality score (only for numerical features)
features_to_score = [col for col in feature_columns 
                   if pd.api.types.is_numeric_dtype(df[col]) and 
                   col not in ['postal_code', 'lattitude', 'longitude']]

if features_to_score:
    robust_scaled = RobustScaler().fit_transform(df[features_to_score])
    df["feature_quality_score"] = MinMaxScaler(feature_range=(0.3, 1.0)).fit_transform(
        robust_scaled.sum(axis=1).reshape(-1, 1))
else:
    print("Warning: No features available for quality score calculation. Using default 0.7")
    df["feature_quality_score"] = 0.7

# Calculate price score
df["price_score"] = 0.7  # default value
if "price" in df.columns:
    error = abs(df["predicted_price"] - df["price"]) / (df["predicted_price"] + 1e-5)
    df["price_score"] = (1 - np.log1p(error)).clip(0.3, 1.0)

# Calculate final rating (10-100)
df["raw_rating"] = (df["price_score"] * 0.75) + (df["feature_quality_score"] * 0.25)
df["raw_rating"] = QuantileTransformer().fit_transform(df[["raw_rating"]])
df["rating"] = MinMaxScaler(feature_range=(10, 100)).fit_transform(df[["raw_rating"]])

# Save results
# Save results - NOW INCLUDING raw_rating
output_cols = feature_columns + [
    'region', 
    'predicted_price', 
    'feature_quality_score', 
    'price_score', 
    'raw_rating',  # Now included in output
    'rating',
    'price'
]
df[output_cols].to_csv("rentometer_predictions_with_rating.csv", index=False)

print(f"\nResults Summary:")
print(f"- Properties processed: {len(df)}")
print(f"- Regions assigned: {df['region'].nunique()}")
print(f"- Raw rating range: {df['raw_rating'].min():.3f}-{df['raw_rating'].max():.3f}")
print(f"- Final rating range: {df['rating'].min():.1f}-{df['rating'].max():.1f}")
print(f"- Avg predicted price: ${df['predicted_price'].mean():,.2f}")