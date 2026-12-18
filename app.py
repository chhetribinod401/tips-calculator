import streamlit as st
import pandas as pd
from io import BytesIO

st.title("Tips Auto हिसाब")

password = st.secrets.get("APP_PASSWORD", "")
username = st.secrets.get("APP_USERNAME", "")
if password and not st.session_state.get("login_ok"):
    user = st.text_input("Username")
    pw = st.text_input("Password", type="password")
    if st.button("Login"):
        if user == username and pw == password:
            st.session_state["login_ok"] = True
            st.rerun()
        else:
            st.error("Username वा password मिलेन")
    st.stop()
if password and st.button("Logout"):
    st.session_state["login_ok"] = False
    st.rerun()

month = st.text_input("महिना / Month", "December 2025")
total = st.number_input("Total tips", value=17160.0)
driver = st.number_input("Driver एक जनालाई", value=40.0)
drivers = st.number_input("Driver कति जना?", value=2)
days_month = st.number_input("महिनाको दिन", value=31)

reste = total - driver * drivers
dining_pool = reste * 0.75
kitchen_pool = reste * 0.25
st.write(f"बाँकी: {reste:.2f}")
st.write(f"Dining 75%: {dining_pool:.2f}")
st.write(f"Kitchen 25%: {kitchen_pool:.2f}")

dining_names = ["JESSICA", "CHAIMA", "BINOD", "DANZEL", "NICOLE",
                "YEE MON", "ELIZABETH", "ERICA", "Karthik", "JOYCE",
                "SAMEER", "Nani", "EPHANTUS", "AKSHAY", "ALAA",
                "SAGAR", "SHADHON", "Anna", "Brenda", "LYDIA",
                "FASI", "RAM", "ALI", "Akbar", "Sanjay", "Jag"]
dining_days = [31, 31, 31, 31, 30, 31, 31, 31, 31, 31,
               31, 31, 31, 31, 31, 31, 31, 31, 31, 31,
               31, 30, 13, 15, 17, 16]
kitchen_names = ["RAMESH", "JAI KISHAN", "CHRISTIAN", "PASHUPATI",
                 "SAIMON", "NAYAN", "JULIUS", "GEORGE", "DOUGLAS",
                 "SHOHAG", "JAMES B", "ROBERT", "SEBEKA", "JAMES",
                 "SOLOMON", "ANTHONY"]


def hisab(title, pool, names, days):
    st.subheader(title)
    key = title + "_data"
    if key not in st.session_state:
        st.session_state[key] = pd.DataFrame({
            "Name": names, "Days": days,
            "Half": [False] * 24 + [True, True] if title == "Dining" else [False] * len(names),
            "Advance": [0.0] * len(names),
            "Signature": [""] * len(names)})
    col1, col2 = st.columns(2)
    with col1:
        new = st.text_input("नयाँ नाम", key=title + "new")
        if st.button("नाम थप्नुहोस्", key=title + "add") and new:
            row = pd.DataFrame([{"Name": new, "Days": days_month,
                                 "Half": False, "Advance": 0.0,
                                 "Signature": ""}])
            st.session_state[key] = pd.concat(
                [st.session_state[key], row], ignore_index=True)
            st.rerun()
    with col2:
        delete = st.selectbox("हटाउने नाम",
