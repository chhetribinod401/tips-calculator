
import streamlit as st

st.title("Tips Calculator")

naam = st.text_input("तपाईंको नाम")
din = st.number_input("कति दिन काम गर्नुभयो?", min_value=0)
pratidin = st.number_input("एक दिनको tips कति?", min_value=0)

if st.button("हिसाब गर्नुहोस्"):
    amount = din * pratidin
    st.success(f"{naam} ले जम्मा {amount} पाउँछ")
