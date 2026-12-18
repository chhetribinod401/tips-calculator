import streamlit as st
import pandas as pd
import calendar
import datetime
import math
from io import BytesIO
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Border, Side
from openpyxl.worksheet.pagebreak import Break

st.set_page_config(page_title="Tips Auto हिसाब", page_icon="💰", layout="wide")
st.markdown("""
<style>
.stApp {background: linear-gradient(180deg,#f7f3ea 0%,#fffdf8 45%,#f3efe4 100%); color:#17352b;}
.block-container {max-width:1120px; padding-top:1.2rem; padding-bottom:3rem;}
.hero {background:linear-gradient(135deg,#123c2e,#1d6a4a 58%,#c9a24b); color:white; border-radius:24px; padding:26px 24px; box-shadow:0 14px 34px rgba(18,60,46,.25); margin-bottom:16px;}
.hero .small {letter-spacing:.18em; font-size:12px; opacity:.85; font-weight:700;}
.hero h1 {margin:6px 0 4px; font-size:34px; line-height:1.15; color:white;}
.hero p {margin:0; font-size:16px; opacity:.95;}
.steps {display:grid; grid-template-columns:repeat(3,1fr); gap:10px; margin:12px 0 20px;}
.step {background:white; border:1px solid #e4dcc8; border-radius:16px; padding:12px; text-align:center; box-shadow:0 5px 16px rgba(60,50,20,.07); font-weight:700;}
.step span {display:block; color:#9a7b24; font-size:12px; letter-spacing:.12em;}
h2,h3 {color:#123c2e !important;}
[data-testid="stMetric"] {background:white; border:1px solid #e4dcc8; border-top:4px solid #c9a24b; border-radius:16px; padding:14px; box-shadow:0 6px 18px rgba(60,50,20,.08);}
[data-testid="stMetricValue"] {color:#123c2e; font-weight:800;}
[data-testid="stExpander"] {background:rgba(255,255,255,.82); border:1px solid #e4dcc8; border-radius:18px; box-shadow:0 6px 18px rgba(60,50,20,.06); margin-bottom:14px;}
[data-testid="stDataFrame"], [data-testid="stDataEditor"] {border:1px solid #ddd2b8; border-radius:16px; overflow:hidden; box-shadow:0 6px 18px rgba(60,50,20,.07);}
.stButton > button, .stDownloadButton > button, [data-testid="stFormSubmitButton"] > button {background:linear-gradient(135deg,#14532d,#1d6a4a); color:white; border:0; border-radius:999px; padding:.65rem 1.15rem; font-weight:800; box-shadow:0 7px 16px rgba(20,83,45,.22);}
.stButton > button:hover, .stDownloadButton > button:hover, [data-testid="stFormSubmitButton"] > button:hover {background:linear-gradient(135deg,#c9a24b,#a9822f); color:white;}
input, textarea, [data-baseweb="select"] > div {border-radius:12px !important;}
@media (max-width:700px){.hero{padding:20px 16px;border-radius:20px}.hero h1{font-size:27px}.steps{grid-template-columns:1fr}.block-container{padding-left:.8rem;padding-right:.8rem}}
</style>
<div class="hero">
  <div class="small">ENTRECOTE CAFÉ DE PARIS · MSHEIREB</div>
  <h1>Tips Auto हिसाब</h1>
  <p>हरेक दिनको tips add गर्नुहोस्, Dining 75% र Kitchen 25% हिसाब आफै बन्छ।</p>
</div>
<div class="steps">
  <div class="step"><span>STEP 1</span>Daily tips add</div>
  <div class="step"><span>STEP 2</span>Staff हिसाब check</div>
  <div class="step"><span>STEP 3</span>Print / Excel download</div>
</div>
""", unsafe_allow_html=True)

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

MONTHS = ["January", "February", "March", "April", "May", "June",
          "July", "August", "September", "October", "November", "December"]
DINING_NAMES = ["JESSICA MARIE LOPEZ", "CHAIMA DHIFAOUI", "BINOD BAHADUR CHHETRI",
    "DANZEL GOVERE", "NICOLE RUGORIRWERA", "YEE MON PHYO", "ELIZABETH NALUNGA",
    "ERICA", "Karthik", "JOYCE", "MOHAMED SAMEER", "Nani", "EPHANTUS", "AKSHAY",
    "ALAA", "SAGAR", "SHADHON CHANDNO", "Anna", "Brenda", "LYDIA", "FASI", "RAM",
    "ALI", "Akbar", "Sanjay", "Jag"]
DINING_DAYS = [31, 31, 31, 31, 30, 31, 31, 31, 31, 31, 31, 31, 31,
               31, 31, 31, 31, 31, 31, 31, 31, 30, 13, 15, 17, 16]
DINING_REMARKS = [0, 300, 0, 100, 50, 0, 28, 60, 10, 0, 0, 10, 0,
                  0, 30, 0, 0, 0, 30, 0, 0, 0, 0, 0, 0, 0]
KITCHEN_NAMES = ["RAMESH BAHADUR CHHETRI", "JAI KISHAN CHINTAPALLI", "CHRISTIAN UBA",
    "PASHUPATI BURAKOTI", "SAIMON CHHETRI", "NAYAN RAI", "SSERUGO JULIUS",
    "GEORGE KESSE", "DOUGLAS DOE", "SHOHAG CHANDRA DAS", "JAMES BOTAH",
    "ROBERT KIPMOL", "SEBEKA MAGAR", "JAMES BEREKOH", "SOLOMON BOATENG",
    "ANTHONY NIGIGE"]
KITCHEN_REMARKS = [50, 10, 0, 10, 10, 10, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]

def make_staff(names, days, remarks):
    return pd.DataFrame({
        "Name": names, "Days": days,
        "HalfDays": [day if name.lower() in ("sanjay", "jag") else 0
                     for name, day in zip(names, days)],
        "Remarks": [float(x) for x in remarks],
        "Signature": [""] * len(names),
        "Hide": [False] * len(names), "Delete": [False] * len(names)})

def clean_staff(df):
    df = df.copy()
    df["Name"] = df["Name"].astype(str)
    df["Days"] = pd.to_numeric(df["Days"], errors="coerce").fillna(0)
    if "HalfDays" not in df and "Half" in df:
        df["HalfDays"] = df["Days"].where(df["Half"].astype(bool), 0)
    df["HalfDays"] = pd.to_numeric(df["HalfDays"], errors="coerce").fillna(0)
    df["Remarks"] = pd.to_numeric(df["Remarks"], errors="coerce").fillna(0.0)
    df["Signature"] = df["Signature"].fillna("").astype(str)
    for col in ("Hide", "Delete"):
        if col not in df:
            df[col] = False
        df[col] = df[col].fillna(False).astype(bool)
    return df[["Name", "Days", "HalfDays", "Remarks", "Signature",
               "Hide", "Delete"]].reset_index(drop=True)

def clean_driver(df):
    df = df.copy()
    df["Name"] = df["Name"].astype(str)
    df["Days"] = pd.to_numeric(df["Days"], errors="coerce").fillna(0)
    df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce").fillna(0.0)
    df["Signature"] = df["Signature"].fillna("").astype(str)
    return df[["Name", "Days", "Amount", "Signature"]].reset_index(drop=True)

if "dining_data" not in st.session_state:
    st.session_state["dining_data"] = make_staff(DINING_NAMES, DINING_DAYS, DINING_REMARKS)
if "kitchen_data" not in st.session_state:
    st.session_state["kitchen_data"] = make_staff(KITCHEN_NAMES, [31] * 16, KITCHEN_REMARKS)
if "driver_data" not in st.session_state:
    st.session_state["driver_data"] = pd.DataFrame({
        "Name": ["Faruk", "Subair"], "Days": [30, 30],
        "Amount": [40.0, 40.0], "Signature": ["", ""]})
st.session_state.setdefault("month_name", "December")
st.session_state.setdefault("year_value", 2025)
st.session_state.setdefault("total_value", 17160.0)
st.session_state.setdefault("card_value", 16792.0)
st.session_state.setdefault("cash_value", 0.0)
st.session_state.setdefault("other_value", 708.0)
st.session_state.setdefault("deduction_value", 340.0)
st.session_state.setdefault("saved_months", {})
if "daily_data" not in st.session_state:
    st.session_state["daily_data"] = pd.DataFrame({
        "Day": range(1, 32), "Cash": [0.0] * 31,
        "Card": [0.0] * 31, "Signature": [""] * 31})

def parse_excel(file, sheet):
    xl = pd.ExcelFile(file)
    if {"Dining", "Kitchen", "Driver"}.issubset(xl.sheet_names):
        dining = clean_staff(pd.read_excel(file, "Dining"))
        kitchen = clean_staff(pd.read_excel(file, "Kitchen"))
        driver = clean_driver(pd.read_excel(file, "Driver"))
        if "Daily" in xl.sheet_names:
            daily = pd.read_excel(file, "Daily")
            for col in ["Day", "Cash", "Card"]:
                daily[col] = pd.to_numeric(daily.get(col, 0), errors="coerce").fillna(0)
            daily["Signature"] = daily.get("Signature", "").fillna("")
            st.session_state["daily_data"] = daily[["Day", "Cash", "Card", "Signature"]]
        total = month = year = None
        if "Info" in xl.sheet_names:
            info = pd.read_excel(file, "Info")
            if len(info):
                total = float(info.iloc[0]["Total"])
                month = str(info.iloc[0]["Month"])
                year = int(info.iloc[0]["Year"])
        return dining, kitchen, driver, total, month, year
    raw = pd.read_excel(file, sheet_name=sheet, header=None)
    headers = [i for i, row in raw.iterrows()
               if str(row.iloc[1]).strip().upper() == "EMPLOYEE NAME"]
    tables, drivers = [], []
    for pos, head in enumerate(headers):
        end = headers[pos + 1] if pos + 1 < len(headers) else len(raw)
        header = [str(x).strip().lower() for x in raw.iloc[head]]
        rem_col = header.index("remarks") if "remarks" in header else 4
        rows = []
        for r in range(head + 1, end):
            no = pd.to_numeric(raw.iloc[r, 0], errors="coerce")
            name = str(raw.iloc[r, 1]).strip()
            if pd.isna(no) or not name or name.lower() == "nan":
                continue
            days = pd.to_numeric(raw.iloc[r, 3], errors="coerce")
            amount = pd.to_numeric(raw.iloc[r, 2], errors="coerce")
            remarks = pd.to_numeric(raw.iloc[r, rem_col], errors="coerce")
            if name.lower() in ("faruk", "subair"):
                drivers.append([name.title(), 30 if pd.isna(days) else days,
                                40.0 if pd.isna(amount) else float(amount), ""])
            else:
                worked = 31 if pd.isna(days) else days
                rows.append([name, worked,
                             worked if name.lower() in ("sanjay", "jag") else 0,
                             0.0 if pd.isna(remarks) else float(remarks), "", False, False])
        if rows:
            tables.append(clean_staff(pd.DataFrame(
                rows, columns=["Name", "Days", "HalfDays", "Remarks", "Signature",
                               "Hide", "Delete"])))
    total = None
    for _, row in raw.iterrows():
        for j, value in enumerate(row):
            if str(value).strip().lower() == "total tips":
                for x in row.iloc[j + 1:j + 4]:
                    number = pd.to_numeric(x, errors="coerce")
                    if not pd.isna(number):
                        total = float(number)
                        break
    dining = tables[0] if tables else st.session_state["dining_data"]
    kitchen = tables[1] if len(tables) > 1 else st.session_state["kitchen_data"]
    driver = clean_driver(pd.DataFrame(
        drivers, columns=["Name", "Days", "Amount", "Signature"])) if drivers else st.session_state["driver_data"]
    return dining, kitchen, driver, total, None, None

with st.expander("💾 महिना save / history"):
    saved = st.session_state["saved_months"]
    col1, col2 = st.columns(2)
    with col1:
        if st.button("यो महिना save गर्नुहोस्"):
            label = f"{st.session_state['month_name']} {st.session_state['year_value']}"
            saved[label] = {
                "dining": st.session_state["dining_data"].copy(),
                "kitchen": st.session_state["kitchen_data"].copy(),
                "driver": st.session_state["driver_data"].copy(),
                "month": st.session_state["month_name"],
                "year": st.session_state["year_value"],
                "total": st.session_state["total_value"],
                "daily": st.session_state["daily_data"].copy()}
            st.success(f"{label} save भयो")
    with col2:
        if saved:
            chosen = st.selectbox("Save गरेको महिना", list(saved.keys()))
            if st.button("Save गरेको महिना खोल्नुहोस्"):
                data = saved[chosen]
                st.session_state["dining_data"] = data["dining"].copy()
                st.session_state["kitchen_data"] = data["kitchen"].copy()
                st.session_state["driver_data"] = data["driver"].copy()
                st.session_state["month_name"] = data["month"]
                st.session_state["year_value"] = data["year"]
                st.session_state["total_value"] = data["total"]
                if "daily" in data:
                    st.session_state["daily_data"] = data["daily"].copy()
                st.session_state["prev_days"] = calendar.monthrange(
                    data["year"], MONTHS.index(data["month"]) + 1)[1]
                st.rerun()
    st.caption("App बन्द भए history जान्छ। सधैँका लागि तल Excel download गरेर राख्नुहोस्, पछि upload गर्न मिल्छ।")

with st.expander("📂 Excel upload गरेर auto भर्ने"):
    upload = st.file_uploader("Tips को Excel file छान्नुहोस्", type=["xlsx"])
    if upload is not None:
        sheet_names = pd.ExcelFile(upload).sheet_names
        sheet = st.selectbox("Sheet छान्नुहोस्", sheet_names)
        if st.button("Excel बाट app मा भर्नुहोस्"):
            dining, kitchen, driver, total, month, year = parse_excel(upload, sheet)
            st.session_state["dining_data"] = dining
            st.session_state["kitchen_data"] = kitchen
            st.session_state["driver_data"] = driver
            if total is not None:
                st.session_state["total_value"] = total
            if month in MONTHS:
                st.session_state["month_name"] = month
            if year:
                st.session_state["year_value"] = year
            st.rerun()

col1, col2, col3 = st.columns(3)
with col1:
    month = st.selectbox("महिना / Month", MONTHS, key="month_name")
with col2:
    year = st.number_input("वर्ष / Year", min_value=2020, max_value=2035, step=1, key="year_value")
days_month = calendar.monthrange(int(year), MONTHS.index(month) + 1)[1]
with col3:
    st.metric("महिनाको दिन", days_month)
if "prev_days" in st.session_state and st.session_state["prev_days"] != days_month:
    old_days = st.session_state["prev_days"]
    for key in ("dining_data", "kitchen_data"):
        data = st.session_state[key].copy()
        data.loc[data["Days"] == old_days, "Days"] = days_month
        st.session_state[key] = data
st.session_state["prev_days"] = days_month
st.write(f"Cash&Card Tips Received from 1-{days_month} {month} {int(year)}")

if st.session_state.pop("set_daily_mode", False):
    st.session_state["total_mode"] = "हरेक दिनको tips बाट auto"
mode = st.radio("Total tips कसरी लेख्ने?",
                ["Total आफै लेख्ने", "हरेक दिनको tips बाट auto", "Breakdown बाट बनाउने"],
                horizontal=True, key="total_mode")
with st.expander("💰 हरेक दिनको tips add गर्ने / Daily tips", expanded=True):
    daily = st.session_state["daily_data"].copy()
    if len(daily) < days_month:
        extra = pd.DataFrame({"Day": range(len(daily) + 1, days_month + 1),
                              "Cash": [0.0] * (days_month - len(daily)),
                              "Card": [0.0] * (days_month - len(daily)),
                              "Signature": [""] * (days_month - len(daily))})
        daily = pd.concat([daily, extra], ignore_index=True)
    daily = daily.head(days_month).copy()
    daily["Day"] = range(1, days_month + 1)
    st.write("आजको Cash र Card लेखेर **Add गर्नुहोस्** थिच्नुहोस्। त्यो दिनमा आफै add हुन्छ।")
    with st.form("daily_add_form", clear_on_submit=True):
        c1, c2, c3 = st.columns(3)
        with c1:
            add_day = st.number_input("Day / दिन", min_value=1, max_value=days_month,
                                      value=min(datetime.date.today().day, days_month), step=1)
        with c2:
            add_cash = st.number_input("Cash tips", min_value=0.0, value=0.0, step=1.0)
        with c3:
            add_card = st.number_input("Card tips", min_value=0.0, value=0.0, step=1.0)
        if st.form_submit_button("आजको tips Add गर्नुहोस्"):
            daily.loc[daily["Day"] == int(add_day), "Cash"] += float(add_cash)
            daily.loc[daily["Day"] == int(add_day), "Card"] += float(add_card)
            st.session_state["daily_data"] = daily
            st.session_state["set_daily_mode"] = True
            st.rerun()
    daily["Total"] = daily["Cash"] + daily["Card"]
    daily_edited = st.data_editor(daily, num_rows="fixed", disabled=["Day", "Total"],
                                  key=f"daily_editor_{month}_{int(year)}_{days_month}")
    daily_clean = daily_edited[["Day", "Cash", "Card", "Signature"]].copy()
    if not daily_clean.equals(st.session_state["daily_data"].head(days_month)):
        st.session_state["daily_data"] = daily_clean
        st.rerun()
    daily_cash = float(daily_clean["Cash"].sum())
    daily_card = float(daily_clean["Card"].sum())
    daily_total = daily_cash + daily_card
    c1, c2, c3 = st.columns(3)
    c1.metric("Daily Cash जम्मा", f"{daily_cash:.0f}")
    c2.metric("Daily Card जम्मा", f"{daily_card:.0f}")
    c3.metric("हरेक दिनको जम्मा", f"{daily_total:.0f}")
    st.caption("माथि हरेक दिनको tips बाट auto छान्दा यही जम्मा Total tips मा आफै set हुन्छ। App बन्द भए नजाओस् भनेर तल Excel download गरेर राख्नुहोस्।")
if mode == "हरेक दिनको tips बाट auto":
    c1, c2 = st.columns(2)
    with c1:
        other = st.number_input("अरू थप / Remarks", key="other_value")
    with c2:
        deduction = st.number_input("कटौती", min_value=0.0, key="deduction_value")
    total = daily_total + other - deduction
    st.session_state["cash_value"] = daily_cash
    st.session_state["card_value"] = daily_card
    st.session_state["total_value"] = total
    st.success(f"Total tips auto set भयो: {total:.0f}")
elif mode == "Total आफै लेख्ने":
    total = st.number_input("Total tips", min_value=0.0, key="total_value")
else:
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        card = st.number_input("Card tips", min_value=0.0, key="card_value")
    with c2:
        cash = st.number_input("Cash tips", min_value=0.0, key="cash_value")
    with c3:
        other = st.number_input("अरू थप / Remarks", key="other_value")
    with c4:
        deduction = st.number_input("कटौती", min_value=0.0, key="deduction_value")
    total = card + cash + other - deduction
    st.session_state["total_value"] = total
    st.success(f"Total tips: {total:.2f}")

st.subheader("🚗 Driver")
driver_edited = st.data_editor(st.session_state["driver_data"], num_rows="dynamic",
                               key="driver_editor")
driver_clean = clean_driver(driver_edited)
if not driver_clean.equals(st.session_state["driver_data"]):
    st.session_state["driver_data"] = driver_clean
    st.rerun()
driver_total = float(driver_clean["Amount"].sum())
reste_pool = total - driver_total
dining_pool = reste_pool * 0.75
kitchen_pool = reste_pool * 0.25
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Total tips", f"{total:.2f}")
c2.metric("Driver जम्मा", f"{driver_total:.2f}")
c3.metric("बाँकी", f"{reste_pool:.2f}")
c4.metric("Dining 75%", f"{dining_pool:.2f}")
c5.metric("Kitchen 25%", f"{kitchen_pool:.2f}")
round_reste = st.checkbox("Reste पूरा number बनाउने", value=True)

def hisab(title, pool, key):
    st.subheader(("🍽️ " if title == "Dining" else "👨‍🍳 ") + title)
    col1, col2 = st.columns(2)
    with col1:
        new = st.text_input("नयाँ नाम", key=title + "new")
        if st.button("नाम थप्नुहोस्", key=title + "add") and new:
            row = pd.DataFrame([{"Name": new, "Days": days_month, "HalfDays": 0,
                                 "Remarks": 0.0, "Signature": "",
                                 "Hide": False, "Delete": False}])
            st.session_state[key] = pd.concat(
                [st.session_state[key], row], ignore_index=True)
            st.rerun()
    with col2:
        names = list(st.session_state[key]["Name"])
        delete = st.selectbox("हटाउने नाम", names, key=title + "del") if names else None
        if st.button("नाम हटाउनुहोस्", key=title + "delete") and delete:
            data = st.session_state[key]
            st.session_state[key] = data[data["Name"] != delete].reset_index(drop=True)
            st.rerun()
    df = clean_staff(st.session_state[key])
    active = ~df["Hide"]
    per_day = pool / days_month if days_month else 0
    per_person = per_day / active.sum() if active.sum() else 0
    partial = active & ((df["Days"] < days_month) | (df["HalfDays"] > 0))
    full = active & ~partial
    df["Amount"] = 0.0
    df.loc[active, "Amount"] = (df.loc[active, "Days"]
                                - df.loc[active, "HalfDays"] / 2) * per_person
    partial_total = df.loc[partial, "Amount"].sum()
    full_amount = (pool - partial_total) / full.sum() if full.sum() else 0
    df.loc[full, "Amount"] = full_amount
    exact_reste = df["Amount"] - df["Remarks"]
    df["Reste"] = exact_reste.apply(math.floor) if round_reste else exact_reste
    df["Adjustment"] = exact_reste - df["Reste"]
    df.loc[~active, ["Reste", "Adjustment"]] = 0
    df["Absent"] = (days_month - df["Days"]).clip(lower=0)
    df.insert(0, "NO.", range(1, len(df) + 1))
    edited = st.data_editor(
        df, num_rows="dynamic", disabled=["NO.", "Absent", "Amount", "Reste", "Adjustment"],
        key=title + str(days_month) + str(round(pool, 2)) + str(len(df))
        + str(active.sum()) + str(round_reste))
    keep = clean_staff(edited)
    if keep["Delete"].any():
        keep = keep[~keep["Delete"]].reset_index(drop=True)
        keep["Delete"] = False
        st.session_state[key] = keep
        st.rerun()
    if not keep.equals(clean_staff(st.session_state[key])):
        st.session_state[key] = keep
        st.rerun()
    if df.loc[active, "Name"].duplicated().any():
        st.warning("एउटै नाम दुईचोटि छ, जाँच गर्नुहोस्")
    if (df.loc[active, "Days"] > days_month).any():
        st.warning("कसैको दिन महिनाको दिनभन्दा धेरै छ")
    if (df.loc[active, "HalfDays"] > df.loc[active, "Days"]).any():
        st.warning("Half दिन जम्मा दिनभन्दा धेरै छ")
    if (df.loc[active, "Remarks"] > df.loc[active, "Amount"]).any():
        st.warning("कसैको Remarks Amount भन्दा धेरै छ")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric(f"{title} staff", int(active.sum()))
    c2.metric("Amount per day", f"{per_day:.2f}")
    c3.metric("Per person per day", f"{per_person:.2f}")
    c4.metric("Full गर्नेले पाउने", f"{full_amount:.2f}")
    st.write(f"Full नगरेको: {partial.sum()} जना, जम्मा {partial_total:.2f}")
    st.write(f"Full गर्ने: {full.sum()} जना")
    st.write(f"Remarks जम्मा: {df.loc[active, 'Remarks'].sum():.2f} | "
             f"Reste जम्मा: {df.loc[active, 'Reste'].sum():.2f} | "
             f"Adjustment: {df.loc[active, 'Adjustment'].sum():.2f}")
    result = df[active].copy().reset_index(drop=True)
    result["NO."] = range(1, len(result) + 1)
    return result

dining = hisab("Dining", dining_pool, "dining_data")
kitchen = hisab("Kitchen", kitchen_pool, "kitchen_data")
all_staff = pd.concat([dining, kitchen], ignore_index=True)
paid = dining["Amount"].sum() + kitchen["Amount"].sum() + driver_total
if abs(total - paid) < 0.01:
    st.success("हिसाब मिल्यो / Total matched")
else:
    st.error(f"हिसाब फरक: {total - paid:.2f}")
with st.expander("📋 Report / list हरू (चाहिँदा खोल्नुहोस्)"):
    st.subheader("📊 Amount / Reste Total")
    left, right = st.columns(2)
    left.metric("Dining Amount Total", f"{dining['Amount'].sum():.0f}")
    left.metric("Dining Reste Total", f"{dining['Reste'].sum():.0f}")
    left.metric("Dining Absent Total", int(dining["Absent"].sum()))
    left.metric("Dining Remarks Total", f"{dining['Remarks'].sum():.0f}")
    left.metric("Dining Adjustment Total", f"{dining['Adjustment'].sum():.0f}")
    right.metric("Kitchen Amount Total", f"{kitchen['Amount'].sum():.0f}")
    right.metric("Kitchen Reste Total", f"{kitchen['Reste'].sum():.0f}")
    right.metric("Kitchen Absent Total", int(kitchen["Absent"].sum()))
    right.metric("Kitchen Remarks Total", f"{kitchen['Remarks'].sum():.0f}")
    right.metric("Kitchen Adjustment Total", f"{kitchen['Adjustment'].sum():.0f}")

    st.subheader("सबैभन्दा धेरै / कम पाउने")
    top = all_staff.loc[all_staff["Amount"].idxmax()]
    low = all_staff.loc[all_staff["Amount"].idxmin()]
    left, right = st.columns(2)
    left.metric("सबैभन्दा धेरै", f"{top['Amount']:.0f}", top["Name"])
    right.metric("सबैभन्दा कम", f"{low['Amount']:.0f}", low["Name"])

    st.subheader("औसत / Average")
    left, right = st.columns(2)
    left.metric("Dining औसत", f"{dining['Amount'].mean():.0f}")
    right.metric("Kitchen औसत", f"{kitchen['Amount'].mean():.0f}")
    st.subheader("धेरै पाउने ५ जना / Top 5")
    top5 = all_staff.sort_values("Amount", ascending=False).head(5)
    st.dataframe(top5[["Name", "Days", "Amount"]], hide_index=True)

    st.subheader("Full नगर्नेहरू / Partial staff")
    partial_all = all_staff[(all_staff["Days"] < days_month) | (all_staff["HalfDays"] > 0)]
    st.dataframe(partial_all[["Name", "Days", "HalfDays", "Absent", "Amount"]], hide_index=True)
    st.subheader("Full गर्नेहरू / Full staff")
    full_all = all_staff[(all_staff["Days"] >= days_month) & (all_staff["HalfDays"] == 0)]
    st.dataframe(full_all[["Name", "Days", "Amount"]], hide_index=True)

    st.subheader("Half / Training staff")
    half_all = all_staff[all_staff["HalfDays"] > 0]
    st.dataframe(half_all[["Name", "Days", "HalfDays", "Amount"]], hide_index=True)
    st.subheader("Advance लिएकाहरू")
    advance_all = all_staff[all_staff["Remarks"] > 0]
    st.dataframe(advance_all[["Name", "Amount", "Remarks", "Reste"]], hide_index=True)

    st.subheader("नाम अनुसार / By name")
    by_name = all_staff.sort_values("Name")
    st.dataframe(by_name[["Name", "Days", "Amount", "Reste"]], hide_index=True)
    st.subheader("कम पाउने ५ जना / Lowest 5")
    low5 = all_staff.sort_values("Amount").head(5)
    st.dataframe(low5[["Name", "Days", "Amount"]], hide_index=True)

    st.subheader("Driver / प्रतिशत")
    left, right = st.columns(2)
    left.metric("Driver जम्मा", f"{driver_total:.0f}")
    left.metric("Driver संख्या", len(driver_clean))
    if reste_pool > 0:
        right.metric("Dining प्रतिशत", f"{dining_pool / reste_pool * 100:.0f}%")
        right.metric("Kitchen प्रतिशत", f"{kitchen_pool / reste_pool * 100:.0f}%")

    st.subheader("आजको मिति / Today")
    import datetime
    st.write(datetime.date.today())
    st.subheader("Dining हिस्सा")
    st.progress(0.75)
    st.write("75%")

    st.subheader("हिसाब सकियो")
    if st.button("हिसाब सकियो 🎉"):
        st.balloons()
        st.success("धन्यवाद Binod!")
    st.subheader("Lesson 100 Summary 🎉")
    st.markdown("# Tips हिसाब सकियो")
    st.write(f"Total tips: {total:.0f}")
    st.write(f"Dining: {len(dining)} जना, Kitchen: {len(kitchen)} जना")

st.subheader("Staff संख्या आफै")
c1, c2, c3 = st.columns(3)
c1.metric("Dining staff", len(dining))
c2.metric("Kitchen staff", len(kitchen))
c3.metric("जम्मा staff", len(all_staff))

st.subheader("🔎 नाम खोज्नुहोस्")
search = st.text_input("नाम लेख्नुहोस्")
if search:
    found = all_staff[all_staff["Name"].str.contains(search, case=False, na=False)]
    st.dataframe(found[["NO.", "Name", "Days", "Amount", "Remarks", "Reste"]])
st.subheader("📈 कसले कति पाउँछ")
st.bar_chart(all_staff, x="Name", y="Amount")

def print_table(df):
    table = df[["NO.", "Name", "Amount", "Days", "Remarks", "Reste", "Signature"]].copy()
    table.columns = ["NO.", "EMPLOYEE NAME", "AMOUNT", "No. of Days Paid",
                     "Remarks", "Reste of Amount", "Signature"]
    for col in ["AMOUNT", "Remarks", "Reste of Amount"]:
        table[col] = table[col].round(0).astype(int)
    return table

def print_html_table(df):
    table = print_table(df)
    total_row = {"NO.": "", "EMPLOYEE NAME": "Total",
                 "AMOUNT": int(table["AMOUNT"].sum()),
                 "No. of Days Paid": "",
                 "Remarks": int(table["Remarks"].sum()),
                 "Reste of Amount": int(table["Reste of Amount"].sum()),
                 "Signature": ""}
    table = pd.concat([table, pd.DataFrame([total_row])], ignore_index=True)
    return table.to_html(index=False)

def make_excel():
    wb = Workbook()
    ws = wb.active
    ws.title = "Print"
    widths = [8, 36, 15, 18, 14, 18, 18]
    for i, width in enumerate(widths, 1):
        ws.column_dimensions[chr(64 + i)].width = width
    bold = Font(bold=True)
    fill = PatternFill("solid", fgColor="D9EAD3")
    border = Border(left=Side(style="thin"), right=Side(style="thin"),
                    top=Side(style="thin"), bottom=Side(style="thin"))
    ws.merge_cells("A1:G1")
    ws["A1"] = "Entrecote Café de Paris - MSHEIREB"
    ws["A1"].font = Font(bold=True, size=14)
    ws.merge_cells("A2:G2")
    ws["A2"] = f"Cash&Card Tips Received from 1-{days_month} {month} {int(year)}"
    ws["A2"].font = bold
    row = 4
    for title, df in [("Dining", dining), ("Kitchen", kitchen)]:
        if title == "Kitchen":
            ws.row_breaks.append(Break(id=row - 1))
        ws.cell(row, 1, title).font = Font(bold=True, size=12)
        row += 1
        table = print_table(df)
        for col, head in enumerate(table.columns, 1):
            cell = ws.cell(row, col, head)
            cell.font, cell.fill, cell.border = bold, fill, border
        row += 1
        for _, item in table.iterrows():
            for col, value in enumerate(item, 1):
                cell = ws.cell(row, col, value)
                cell.border = border
                if col in (3, 5, 6):
                    cell.number_format = "0"
            row += 1
        ws.cell(row, 2, "Total").font = bold
        for col, name in [(3, "AMOUNT"), (5, "Remarks"), (6, "Reste of Amount")]:
            cell = ws.cell(row, col, float(table[name].sum()))
            cell.font, cell.border, cell.number_format = bold, border, "0.00"
        row += 2
    ws.print_area = f"A1:G{row - 1}"
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.page_setup.orientation = "portrait"
    for title, data in [("Dining", st.session_state["dining_data"]),
                        ("Kitchen", st.session_state["kitchen_data"]),
                        ("Driver", driver_clean),
                        ("Daily", st.session_state["daily_data"])]:
        sheet = wb.create_sheet(title)
        sheet.append(list(data.columns))
        for _, item in data.iterrows():
            sheet.append(list(item))
    info = wb.create_sheet("Info")
    info.append(["Month", "Year", "Total", "Days"])
    info.append([month, int(year), float(total), days_month])
    output = BytesIO()
    wb.save(output)
    return output.getvalue()

def make_print_html():
    return f"""<html><head><meta charset="utf-8"><style>
    @page{{size:A4 portrait;margin:10mm}}
    body{{font-family:sans-serif;margin:0}}
    .page{{page-break-after:always}}
    .page:last-child{{page-break-after:auto}}
    table{{border-collapse:collapse;width:100%}}
    th,td{{border:1px solid #999;padding:4px;text-align:left;font-size:12px}}
    th{{background:#D9EAD3}}
    td:last-child{{min-width:110px;height:24px}}
    h2,h3{{margin:4px 0}}</style></head><body>
    <div class="page">
    <h2>Entrecote Café de Paris - MSHEIREB</h2>
    <h3>Cash&Card Tips Received from 1-{days_month} {month} {int(year)}</h3>
    <h3>Dining</h3>{print_html_table(dining)}
    </div>
    <div class="page">
    <h2>Entrecote Café de Paris - MSHEIREB</h2>
    <h3>Cash&Card Tips Received from 1-{days_month} {month} {int(year)}</h3>
    <h3>Kitchen</h3>{print_html_table(kitchen)}
    </div>
    <script>window.print()</script></body></html>"""
st.subheader("🖨️ Download / Print")
st.download_button("Excel download", make_excel(),
                   f"tips-{month}-{int(year)}.xlsx",
                   "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
st.download_button("Print file download", make_print_html(),
                   f"tips-print-{month}-{int(year)}.html", "text/html")
st.download_button("CSV download", all_staff.to_csv(index=False),
                   "tips.csv", "text/csv")
message = (f"{month} {int(year)} tips हिसाब\nTotal tips: {total:.2f}\n"
           f"Driver: {driver_total:.2f}\nDining 75%: {dining_pool:.2f}\n"
           f"Kitchen 25%: {kitchen_pool:.2f}\nDining staff: {len(dining)} जना\n"
           f"Kitchen staff: {len(kitchen)} जना")
st.text_area("Message copy गर्नुहोस्", message)
st.caption("Tips Auto हिसाब - Binod")
