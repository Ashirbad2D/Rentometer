import pandas as pd
import numpy as np
import joblib
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.preprocessing import StandardScaler
from xgboost import XGBRegressor
from sklearn.metrics import mean_squared_error, r2_score
import os

# -----------------------------
# ✅ Load and Preprocess Data
# -----------------------------
df = pd.read_csv("src/assets/rentormeter_data.csv")

# Standardize column names
df.columns = [col.strip().lower().replace(" ", "_") for col in df.columns]
df.drop(columns=["id", "date"], inplace=True, errors="ignore")
df["house_age"] = 2025 - df["built_year"]
df.drop(columns=["built_year"], inplace=True, errors="ignore")

# -----------------------------
# ✅ Define Feature Columns
# -----------------------------
feature_columns = [
    "number_of_bedrooms", "number_of_bathrooms", "living_area", "lot_area",
    "number_of_floors", "waterfront_present", "number_of_views",
    "condition_of_the_house", "grade_of_the_house",
    "area_of_the_house(excluding_basement)", "area_of_the_basement",
    "renovation_year", "postal_code", "lattitude", "longitude",
    "living_area_renov", "lot_area_renov", "number_of_schools_nearby",
    "distance_from_the_airport", "house_age"
]

# -----------------------------
# ✅ Remove Outliers (IQR Method)
# -----------------------------
def remove_outliers_iqr(df, features):
    for feature in features:
        Q1 = df[feature].quantile(0.25)
        Q3 = df[feature].quantile(0.75)
        IQR = Q3 - Q1
        df = df[(df[feature] >= (Q1 - 1.5 * IQR)) & (df[feature] <= (Q3 + 1.5 * IQR))]
    return df

df = remove_outliers_iqr(df, feature_columns)

# -----------------------------
# ✅ Train/Test Split and Scaling
# -----------------------------
X = df[feature_columns]
y = df["price"]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# -----------------------------
# ✅ XGBoost Hyperparameter Tuning
# -----------------------------
xgb_params = {
    'n_estimators': [100, 200, 300],
    'learning_rate': [0.01, 0.05, 0.1],
    'max_depth': [3, 5, 7],
    'subsample': [0.7, 0.8, 1.0],
    'colsample_bytree': [0.7, 0.8, 1.0],
    'gamma': [0, 1, 5],
    'reg_alpha': [0, 0.1, 1],
    'reg_lambda': [1, 1.5, 2]
}

xgb = XGBRegressor(eval_metric='rmse', random_state=42)
grid_search = GridSearchCV(xgb, xgb_params, cv=5, scoring='r2', n_jobs=-1)
grid_search.fit(X_train_scaled, y_train)

# -----------------------------
# ✅ Evaluate Best Model
# -----------------------------
best_model = grid_search.best_estimator_
y_pred = best_model.predict(X_test_scaled)

print(f"\n🔍 Best XGBoost Parameters: {grid_search.best_params_}")
print(f"Test RMSE: {np.sqrt(mean_squared_error(y_test, y_pred)):,.2f}")
print(f"Test R²: {r2_score(y_test, y_pred):.4f}")

# -----------------------------
# ✅ Retrain on Full Data and Save Artifacts
# -----------------------------
final_scaler = StandardScaler()
X_full_scaled = final_scaler.fit_transform(X)

best_model.fit(X_full_scaled, y)

# CRITICAL: Set feature names explicitly
best_model.get_booster().feature_names = feature_columns

# Verify feature names are set
print("\n🔧 Model feature names verification:")
print(best_model.get_booster().feature_names)

# Create directory if it doesn't exist
os.makedirs("src/assets", exist_ok=True)

# Save artifacts with feature names preserved
joblib.dump(best_model, "src/assets/XGBoost_model.pkl")
joblib.dump(final_scaler, "src/assets/scaler.pkl")
joblib.dump(feature_columns, "src/assets/feature_columns.pkl")

print("\n✅ XGBoost training complete. Artifacts saved with:")
print(f"- Feature names: {feature_columns}")
print(f"- Feature count: {len(feature_columns)}")
print(f"- Best params: {grid_search.best_params_}")