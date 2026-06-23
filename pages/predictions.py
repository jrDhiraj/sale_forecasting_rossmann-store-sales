import streamlit as st
import pandas as pd
import joblib
import shap
import matplotlib.pyplot as plt
import sys
from pathlib import Path
import plotly.express as px

# ----------------------------
# PATH SETUP
# ----------------------------

ROOT_DIR = Path(__file__).resolve().parent.parent

if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))

from pipeline.FeatureEngineering import FeatureEngineering

# ----------------------------
# PAGE CONFIG
# ----------------------------

st.set_page_config(
    page_title="Sales Prediction",
    layout="wide"
)

# ----------------------------
# LOAD PIPELINE
# ----------------------------

pipeline = joblib.load(
    ROOT_DIR / "rossmann_pipeline.pkl"
)

st.success("Pipeline Loaded Successfully")

# ----------------------------
# USER INPUT DATA
# ----------------------------

new_data = st.session_state.get("input_data")

if new_data is not None:
    st.subheader("Input Data")
    st.dataframe(new_data)

# ----------------------------
# PREDICTION
# ----------------------------

if new_data is not None:

    prediction = pipeline.predict(new_data)

    st.metric(
        "Predicted Sales",
        f"{prediction[0]:,.0f}"
    )

# ----------------------------
# SHAP ANALYSIS DATA
# ----------------------------

df = pd.read_csv(
    ROOT_DIR /
    "rossmann-store-sales" /
    "new_df_to_train.csv"
)

X = df.drop("Sales", axis=1)

sample = X.sample(
    min(100, len(X)),
    random_state=42
)

# ----------------------------
# FEATURE ENGINEERING
# ----------------------------

X_fe = pipeline.named_steps[
    "feature_engineering"
].transform(sample)

# ----------------------------
# PREPROCESSING
# ----------------------------

X_processed = pipeline.named_steps[
    "preprocessing"
].transform(X_fe)

# ----------------------------
# MODEL
# ----------------------------

xgb_model = pipeline.named_steps[
    "model"
]

# ----------------------------
# FEATURE NAMES
# ----------------------------

feature_names = pipeline.named_steps[
    "preprocessing"
].get_feature_names_out()




importance = xgb_model.feature_importances_

imp_df = pd.DataFrame({
    "Feature": feature_names,
    "Importance": importance
})

imp_df = (
    imp_df
    .sort_values(
        "Importance",
        ascending=False
    )
    .head(15)
)


# ----------------------------
# SHAP VALUES
# ----------------------------

with st.spinner("Generating SHAP Analysis..."):

    explainer = shap.Explainer(
    xgb_model.predict,
    X_processed
)

    shap_values = explainer(
        X_processed
    )

# ----------------------------
# SHAP FEATURE IMPORTANCE
# ----------------------------

fig = px.bar(
    imp_df,
    x="Importance",
    y="Feature",
    orientation="h",
    title="Top Important Features"
)

st.plotly_chart(
    fig,
    use_container_width=True
)

# ----------------------------
# BACK BUTTON
# ----------------------------

if st.button("Predict Another Data"):
    st.switch_page("app.py")