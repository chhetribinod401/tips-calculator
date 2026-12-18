
import streamlit as st

st.title("Tips Calculator")

naam = st.text_input("तपाईंको नाम")
din = st.number_input("कति दिन काम गर्नुभयो?", min_value=0)
pratidin = st.number_input("एक दिनको tips कति?", min_value=0)

if st.button("हिसाब गर्नुहोस्"):
    amount = din * pratidin
    st.success(f"{naam} ले जम्मा {amount} पाउँछ")
    import pandas as pd

st.title("Tips File Upload")

file = st.file_uploader("Tips को Excel file छान्नुहोस्", type=["xlsx"])

if file is not None:
    xl = pd.ExcelFile(file)
    sheet = st.selectbox("महिना छान्नुहोस्", xl.sheet_names)

    raw = pd.read_excel(file, sheet_name=sheet, header=None)
    header_row = 0
    for i, row in raw.iterrows():
        if "EMPLOYEE NAME" in row.values:
            header_row = i
            break

    df = pd.read_excel(file, sheet_name=sheet, header=header_row)
    df = df[pd.to_numeric(df["NO."], errors="coerce").notna()]
    df["AMOUNT"] = pd.to_numeric(df["AMOUNT"], errors="coerce")

    st.dataframe(df)
    st.success(f"जम्मा tips: {df['AMOUNT'].sum():.2f}")
