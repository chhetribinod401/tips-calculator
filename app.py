
import streamlit as st
import pandas as pd

st.title("Tips Auto हिसाब")

total_tips = st.number_input("Total tips", min_value=0.0, value=17160.0, step=10.0)
driver_amount = st.number_input("Driver लाई दिने (एक जनालाई)", min_value=0.0, value=40.0, step=5.0)
driver_count = st.number_input("Driver कति जना?", min_value=0, value=2, step=1)
month_days = st.number_input("महिनाको जम्मा दिन", min_value=1, value=31, step=1)

driver_total = driver_amount * driver_count
reste = total_tips - driver_total
dining_pool = reste * 0.75
kitchen_pool = reste * 0.25

st.write(f"Driver जम्मा: {driver_total:.2f}")
st.write(f"बाँकी (Reste): {reste:.2f}")
st.write(f"Dining 75%: {dining_pool:.2f}")
st.write(f"Kitchen 25%: {kitchen_pool:.2f}")

dining_staff = [
    "JESSICA MARIE LOPEZ", "CHAIMA DHIFAOUI", "BINOD BAHADUR CHHETRI",
    "DANZEL GOVERE", "NICOLE RUGORIRWERA", "YEE MON PHYO",
    "ELIZABETH NALUNGA", "ERICA", "Karthik", "JOYCE",
    "MOHAMED SAMEER", "Nani", "EPHANTUS", "AKSHAY", "ALAA",
    "SAGAR", "SHADHON CHANDNO", "Anna", "Brenda", "LYDIA",
    "FASI", "RAM", "ALI", "Akbar", "Sanjay", "Jag",
]
dining_days = [31, 31, 31, 31, 30, 31, 31, 31, 31, 31,
               31, 31, 31, 31, 31, 31, 31, 31, 31, 31,
               31, 30, 13, 15, 17, 16]
dining_half = [False] * 24 + [True, True]

kitchen_staff = [
    "RAMESH BAHADUR CHHETRI", "JAI KISHAN CHINTAPALLI", "CHRISTIAN UBA",
    "PASHUPATI BURAKOTI", "SAIMON CHHETRI", "NAYAN RAI",
    "SSERUGO JULIUS", "GEORGE KESSE", "DOUGLAS DOE",
    "SHOHAG CHANDRA DAS", "JAMES BOTAH", "ROBERT KIPMOL",
    "SEBEKA MAGAR", "JAMES BEREKOH", "SOLOMON BOATENG", "ANTHONY NIGIGE",
]


def hisab(title, pool, names, days, half):
    st.subheader(title)
    key = title + "_data"
    if key not in st.session_state:
        st.session_state[key] = pd.DataFrame({
            "EMPLOYEE NAME": names,
            "Days": days,
            "Half": half,
            "Advance": [0.0] * len(names),
        })
    df = st.session_state[key].copy()
    staff_count = len(df)
    per_day = pool / month_days
    per_person_day = per_day / staff_count if staff_count else 0
    df["Amount"] = df["Days"] * per_person_day
    df.loc[df["Half"], "Amount"] = df.loc[df["Half"], "Amount"] / 2
    partial = df[df["Days"] < month_days]
    partial_total = partial["Amount"].sum()
    full_count = len(df[df["Days"] >= month_days])
    full_amount = (pool - partial_total) / full_count if full_count else 0
    df.loc[df["Days"] >= month_days, "Amount"] = full_amount
    df["Reste"] = df["Amount"] - df["Advance"]
    edited = st.data_editor(
        df, num_rows="dynamic", key=title,
        disabled=["Amount", "Reste"],
    )
    new_data = edited[["EMPLOYEE NAME", "Days", "Half", "Advance"]]
    if not new_data.equals(st.session_state[key]):
        st.session_state[key] = new_data
        st.rerun()
    st.write(f"Per day: {per_day:.2f}")
    st.write(f"Per person per day: {per_person_day:.2f}")
    st.write(f"Full नगरेको: {len(partial)} जना, जम्मा {partial_total:.2f}")
    st.write(f"Full दिन काम गर्ने: {full_count} जना")
    st.success(f"Full दिन काम गर्नेले पाउने: {full_amount:.2f}")


hisab("Dining (75%)", dining_pool, dining_staff, dining_days, dining_half)
hisab("Kitchen (25%)", kitchen_pool,
      kitchen_staff, [31] * len(kitchen_staff), [False] * len(kitchen_staff))
