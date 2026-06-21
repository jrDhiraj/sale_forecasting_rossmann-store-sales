import streamlit as st

st.set_page_config(
    page_title="main_page"
)

def input_from_page():
    no_of_customer = st.number_input("Enter the Number of Customer", key = "no_of_customer", )
    day_of_week = st.number_input("Enter the Number of Customer", key = "day_of_week")
    is_promo = st.number_input("Enter the Number of Customer",key =  "is_open")
    is_open = st.number_input("Enter the Number of Customer",key =  "is_promo")
    promo_day_of_week = day_of_week * is_promo

    if day_of_week != 0:
        customerPerweek  = no_of_customer / day_of_week
    else:
        customerPerweek = 0
    open_in_day_of_week = day_of_week * is_open
    open_promo = is_open * is_promo

input_from_page()

