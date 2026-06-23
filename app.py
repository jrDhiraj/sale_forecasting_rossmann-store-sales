import streamlit as st
import pandas as pd

# 1. Set page config (Merged the duplicates into one call)
st.set_page_config(
    page_title="Data Input Portal",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. Advanced Custom CSS for a vibrant theme
st.html("""
    <style>
        /* Remove default Streamlit top padding and header gap */
        .block-container {
            padding-top: 2rem !important;
            padding-bottom: 2rem !important;
        }
        header[data-testid="stHeader"] {
            background: transparent !important;
            height: 0px !important;
        }

        /* Gradient & Border styling for Box 1 (Store Status) - Vibrant Blue/Teal */
        div[data-testid="stVComponent"] > div:has(div[data-key="my_custom_box1"]) {
            background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
            border: 2px solid #06b6d4; /* Neon Teal Border */
            border-radius: 16px;
            padding: 28px;
            margin-bottom: 20px;
            box-shadow: 0 10px 25px rgba(6, 182, 212, 0.15);
        }

        /* Gradient & Border styling for Box 2 (Store Config) - Vibrant Purple/Pink */
        div[data-testid="stVComponent"] > div:has(div[data-key="my_custom_box2"]) {
            background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
            border: 2px solid #d946ef; /* Neon Pink/Purple Border */
            border-radius: 16px;
            padding: 28px;
            margin-bottom: 20px;
            box-shadow: 0 10px 25px rgba(217, 70, 239, 0.15);
        }
        
        /* Light mode fallback override if user doesn't use dark mode */
        @media (prefers-color-scheme: light) {
            div[data-testid="stVComponent"] > div:has(div[data-key="my_custom_box1"]) {
                background: linear-gradient(135deg, #f0fdfa 0%, #e0f2fe 100%);
            }
            div[data-testid="stVComponent"] > div:has(div[data-key="my_custom_box2"]) {
                background: linear-gradient(135deg, #fdf4ff 0%, #fae8ff 100%);
            }
        }

        /* Colorful Custom Headers */
        .header-box1 {
            font-size: 22px;
            font-weight: 700;
            color: #06b6d4 !important; /* Teal text */
            margin-bottom: 18px;
            border-bottom: 2px solid rgba(6, 182, 212, 0.2);
            padding-bottom: 8px;
        }
        
        .header-box2 {
            font-size: 22px;
            font-weight: 700;
            color: #d946ef !important; /* Pink text */
            margin-bottom: 18px;
            border-bottom: 2px solid rgba(217, 70, 239, 0.2);
            padding-bottom: 8px;
        }

        /* Global style tweak for input text labels inside containers to ensure readability */
        label p {
            font-weight: 600 !important;
            font-size: 14px !important;
        }
    </style>
""")

def input_from_page():
    # Styled Main Title
    st.markdown('<h1 style="text-align: center; color: #ff4b4b; margin-bottom: 25px;">⚡Store Sales Predictions App </h1>', unsafe_allow_html=True)
    
    # Creating two columns for side-by-side containers
    col1, col2 = st.columns(2, gap="large")

    with col1:
        with st.container(key="my_custom_box1"):
            st.markdown('<div class="header-box1">🏬 Store Status & Marketing</div>', unsafe_allow_html=True)
            no_of_customer = st.number_input("Enter the Number of Customers", key="no_of_customer", min_value=0, max_value=999999)
            is_promo = st.selectbox("Select shop promotion status", options=["Not_promoting", "Promoting"])
            is_open = st.selectbox("Select shop open status", options=["open", "close"])

    with col2:
        with st.container(key="my_custom_box2"):
            st.markdown('<div class="header-box2">📋 Core Store Configuration</div>', unsafe_allow_html=True)
            day_of_week = st.number_input("Enter the Day of the Week (1-7)", key="day_of_week", min_value=1, max_value=7)   
            StoreType = st.selectbox("Select store type", options=["a", "b", "c", "d"])
            Assortment = st.selectbox("Select Assortment", options=["a", "b", "c"])
            Competition_bucket = st.selectbox("Select competition bucket", options=["near", "medium", "far", "very far"])

    # Mapping logic
    promo_value = 1 if is_promo == "Promoting" else 0
    open_value = 1 if is_open == "open" else 0

    Promo_day_of_week= promo_value * day_of_week
    open_in_day_of_week = open_value * day_of_week

    if day_of_week == 0:
        CustomerPerweek= 0
    else:
        CustomerPerweek = no_of_customer / day_of_week


    new_data = pd.DataFrame({  
        "Customers": [no_of_customer],
        "Promo": [promo_value],
        "Open": [open_value],
        "DayOfWeek": [day_of_week],
        "StoreType": [StoreType],
        "Assortment": [Assortment],
        "Competition_bucket": [Competition_bucket],
        "Promo_day_of_week":[Promo_day_of_week],
        "CustomerPerweek":[CustomerPerweek],
        "open_in_day_of_week":[open_in_day_of_week]
    })

    return new_data

# Call the function
inputs = input_from_page()

# Visual feedback to show it works
st.write("---")
st.success("🎉 Production Data Frame Structured Successfully!")

# Displaying data with a nice header
st.markdown("##### 🔍 Real-Time DataFrame Payload")
st.dataframe(inputs, use_container_width=True)

if input is not None:
    is_clicked = st.button("Analyse", type = 'primary',)

    if is_clicked == True:  
        st.session_state['input_data'] = inputs
        st.switch_page("pages/predictions.py")
