import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import sys

# --- 1. PRO CONFIGURATION ---
st.set_page_config(
    page_title="Rossmann Sales Dashboard",
    page_icon="🏪",
    layout="wide",  # 'wide' layout uses more screen real estate
    initial_sidebar_state="expanded"
)

# --- 2. CUSTOM CSS (The "Pro" Look) ---
# We inject CSS to style the background, create card containers, and style fonts.
st.markdown("""
<style>
    /* Main Background */
    .stApp {
        background-color: #f0f2f6;
    }
    
    /* Card Styling */
    .css-card {
        border-radius: 10px;
        padding: 20px;
        background-color: white;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        margin-bottom: 20px;
        transition: transform 0.2s;
    }
    .css-card:hover {
        transform: translateY(-2px);
    }
    
    /* Custom Headers */
    .pro-header {
        color: #2c3e50;
        font-weight: 700;
        font-size: 1.5rem;
        margin-bottom: 10px;
        border-left: 5px solid #3498db;
        padding-left: 10px;
    }
    
    /* Metric Value Styling */
    .metric-value {
        font-size: 2rem;
        font-weight: bold;
        color: #2980b9;
    }
    .metric-label {
        font-size: 0.9rem;
        color: #7f8c8d;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
</style>
""", unsafe_allow_html=True)

# --- 3. LOGIC & DATA LOADING ---
ROOT_DIR = Path(__file__).resolve().parent.parent

if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))

# Initialize df
df = None

# Sidebar for Navigation/Status
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/3081/3081559.png", width=50)
    st.title("Control Panel")
    st.info("System Status: **Online**")
    st.write("Current Model: **XGBoost**")
    st.write("---")
    st.caption(f"📍 Root Path: {ROOT_DIR}")

# Load Data
try:
    # Attempt to load data
    file_path = ROOT_DIR / "rossmann-store-sales" / "new_df_to_train.csv"
    df = pd.read_csv(file_path)
except Exception as e:
    st.error(f"⚠️ **Data Load Error:** Could not find file at `{ROOT_DIR}/rossmann-store-sales/new_df_to_train.csv`.")
    st.stop()  # Stop execution if data fails

# --- 4. DASHBOARD LAYOUT ---

# Top Header Section
st.title("🏪 Rossmann Store Sales")
st.markdown("### Interactive Forecasting Performance Dashboard")
st.markdown("---")

if df is not None:
    # --- ROW 1: KEY METRICS (Custom HTML Cards) ---
    st.markdown('<p class="pro-header">Dataset Vital Statistics</p>', unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)

    # Helper to create a card
    def make_card(title, value, icon):
        return f"""
        <div class="css-card">
            <div class="metric-label">{icon} {title}</div>
            <div class="metric-value">{value}</div>
        </div>
        """

    with col1:
        st.markdown(make_card("Total Records", f"{df.shape[0]:,}", "📂"), unsafe_allow_html=True)
    with col2:
        st.markdown(make_card("Features", f"{df.shape[1]}", "📊"), unsafe_allow_html=True)
    with col3:
        st.markdown(make_card("Target R²", "0.92", "🎯"), unsafe_allow_html=True)
    with col4:
        st.markdown(make_card("Best RMSE", "927.6", "📉"), unsafe_allow_html=True)

    # --- ROW 2: DATA PREVIEW ---
    st.markdown("###") # Spacer
    with st.expander("🔍 View Raw Training Data (Click to Expand)", expanded=False):
        st.dataframe(df.sample(8), use_container_width=True)

    st.divider()

    # --- ROW 3: CHAMPION MODEL PERFORMANCE ---
    c1, c2 = st.columns([1, 2])
    
    with c1:
        st.markdown('<p class="pro-header">🏆 Champion Model</p>', unsafe_allow_html=True)
        st.info("**XGBoost Regressor** is the current champion model based on validation scores.")
        
        # Using Streamlit native metrics for the breakdown
        st.metric("Adjusted R² Score", "0.92", delta="High Accuracy")
        st.metric("Mean Absolute Error", "631.69", delta="-12.5 vs Baseline", delta_color="inverse")
        
    with c2:
        st.markdown('<p class="pro-header">Performance Visualization</p>', unsafe_allow_html=True)
        # Load Image
        image_path = ROOT_DIR / "img" / "scatter_output.png"
        
        if image_path.exists():
            st.image(str(image_path), caption="Actual vs Predicted Sales (Log Scale)", use_container_width=True)
        else:
            # Fallback if image missing - show a placeholder card
            st.warning(f"Plot image not found at: {image_path}")
            st.markdown("""
            <div style="height: 300px; background: #eee; display: flex; align-items: center; justify-content: center; border-radius: 10px; color: #888;">
                Scatter Plot Image Placeholder
            </div>
            """, unsafe_allow_html=True)

    st.divider()

    # --- ROW 4: LEADERBOARD (Styled Dataframe) ---
    st.markdown('<p class="pro-header">🔄 Model Leaderboard</p>', unsafe_allow_html=True)

    comparison_data = {
        "Model": ["XGBoost (Champion)", "Random Forest", "Linear Regression"],
        "R² Score": [0.9200, 0.9225, 0.9066], # Fixed 0.09 typo to 0.9066
        "MAE": [631.6871, 652.4381, 790.4880],
        "RMSE": [927.5995, 956.6947, 1050.2244],
        "MSE": [860440.81, 915264.81, 1102971.38],
    }

    leaderboard = pd.DataFrame(comparison_data)
    leaderboard = leaderboard.set_index("Model")

    # Apply Gradient Styling (Pandas Styler)
    # Highlights high R2 in Blue, Low Errors in Green
    styled_df = (leaderboard.style
                 .background_gradient(subset=["R² Score"], cmap="Blues")
                 .background_gradient(subset=["MAE", "RMSE", "MSE"], cmap="Reds")
                 .format("{:.4f}"))

    st.dataframe(styled_df, use_container_width=True)
