import pandas as pd
from pathlib import Path
import joblib

from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.preprocessing import OneHotEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.base import BaseEstimator, TransformerMixin
from pipeline.FeatureEngineering import FeatureEngineering
import xgboost as xgb


# --------------------
# LOAD DATA
# --------------------
BASE_dir = Path.cwd().resolve().parent
print(BASE_dir)

BASE_DIR = BASE_dir

csv_path = (
    BASE_DIR / "SALE_FORECASTING" / "rossmann-store-sales"
    / "new_df_to_train.csv"
)

print(f"Loading file: {csv_path}")

df = pd.read_csv(csv_path)

if "Unnamed: 0" in df.columns:
    df = df.drop("Unnamed: 0", axis=1)


# --------------------
# FEATURES / TARGET
# --------------------

X = df.drop("Sales", axis=1)
y = df["Sales"]


# --------------------
# TRAIN TEST SPLIT
# --------------------

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.33,
    random_state=42
)


# --------------------
# FEATURE ENGINEERING
# --------------------

temp_X = FeatureEngineering().transform(
    X_train
)

num_cols = temp_X.select_dtypes(
    include=["number"]
).columns

cat_cols = temp_X.select_dtypes(
    include=["object", "category"]
).columns


# --------------------
# PREPROCESSOR
# --------------------

preprocessor = ColumnTransformer(
    transformers=[
        (
            "num",
            StandardScaler(),
            num_cols
        ),
        (
            "cat",
            OneHotEncoder(
                handle_unknown="ignore"
            ),
            cat_cols
        )
    ]
)


# --------------------
# MODEL
# --------------------

model = xgb.XGBRegressor(
    n_estimators=200,
    learning_rate=0.05,
    max_depth=8,
    random_state=42,
    n_jobs=-1
)


# --------------------
# PIPELINE
# --------------------

pipeline = Pipeline([
    (
        "feature_engineering",
        FeatureEngineering()
    ),

    (
        "preprocessing",
        preprocessor
    ),

    (
        "model",
        model
    )
])


# --------------------
# TRAIN
# --------------------


# class FeatureEngineering(BaseEstimator, TransformerMixin):

#     def fit(self, X, y=None):
#         return self

#     def transform(self, X):

#         X = X.copy()

#         X["Promo_day_of_week"] = (
#             X["Promo"] * X["DayOfWeek"]
#         )

#         X["Promo_Open"] = (
#             X["Promo"] * X["Open"]
#         )

#         X["Weekend"] = (
#             X["DayOfWeek"].isin([6, 7])
#         ).astype(int)

#         X["Promo_Weekend"] = (
#             X["Promo"] * X["Weekend"]
#         )

#         return X

pipeline = Pipeline([
    ("feature_engineering", FeatureEngineering()),
    ("preprocessing", preprocessor),
    ("model", model)
])

pipeline.fit(X_train, y_train)


# --------------------
# PREDICT
# --------------------

y_pred = pipeline.predict(
    X_test
)


# --------------------
# EVALUATE
# --------------------

mse = mean_squared_error(
    y_test,
    y_pred
)

r2 = r2_score(
    y_test,
    y_pred
)

print(f"MSE : {mse:.2f}")
print(f"R2  : {r2:.4f}")


# --------------------
# SAVE MODEL
# --------------------

joblib.dump(
    pipeline,
    "rossmann_pipeline.pkl",
)

print(
    "Pipeline Saved Successfully"
)