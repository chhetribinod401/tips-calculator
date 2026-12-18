import streamlit as st
import pandas as pd
from io import BytesIO

lang = st.selectbox("भाषा / Language", ["नेपाली", "English"])
if lang == "नेपाली":
    T = {
        "title": "Tips Auto हिसाब", "total": "Total tips",
        "driver_amt": "Driver लाई दिने (एक जनालाई)",
        "driver_no": "Driver कति जना?", "month": "महिनाको जम्मा दिन",
        "driver_total": "Driver जम्मा", "reste": "बाँकी (Reste)",
        "new_name": "नयाँ नाम", "add": "नाम थप्नुहोस्",
        "del_name": "हटाउने नाम छान्नुहोस्", "delete": "नाम हटाउनुहोस्",
        "per_day": "Per day", "per_person": "Per person per day",

        "partial": "Full नगरेको", "jana": "जना", "jamma": "जम्मा",
        "full_no": "Full दिन काम गर्ने",
        "full_amt": "Full दिन काम गर्नेले पाउने",
        "download": "Excel download गर्नुहोस्",
        "print": "Print गर्नुहोस्",
    }
else:
    T = {
        "title": "Tips Auto Calculation", "total": "Total tips",
        "driver_amt": "Driver amount (per driver)",
        "driver_no": "How many drivers?", "month": "Total days in month",
        "driver_total": "Driver total", "reste": "Remaining (Reste)",
        "new_name": "New name", "add": "Add name",
        "del_name": "Select name to delete", "delete": "Delete name",
        "per_day": "Per day", "per_person": "Per person per day",
        "partial": "Not full month", "jana": "staff", "jamma": "total",
        "full_no": "Full-day staff",
        "full_amt": "Each full-day staff gets",
        "download": "Download Excel",
        "print": "Print",
    }
st.title(T["title"])

app_username = st.secrets.get("APP_USERNAME", "")
app_password = st.secrets.get("APP_PASSWORD", "")
if app_password and not st.session_state.get("login_ok"):
    typed_user = st.text_input("Username")
    typed_pass = st.text_input("Password", type="password")
    if st.button("Login"):
        if typed_user == app_username and typed_pass == app_password:
            st.session_state["login_ok"] = True
            st.rerun()
        else:
            st.error("Username वा password मिलेन / Wrong username or password")
    st.stop()

if app_password:
    if st.button("Logout / बाहिर निस्कनुहोस्"):
        st.session_state["login_ok"] = False
        st.rerun()
else:
    st.warning("Lock लागेको छैन / Password not set")

month_name = st.text_input("महिना / Month", value="December 2025")
hisab_date = st.date_input("मिति / Date")
total_tips = st.number_input(T["total"], min_value=0.0, value=17160.0, step=10.0)
driver_amount = st.number_input(T["driver_amt"], min_value=0.0, value=40.0, step=5.0)
driver_count = st.number_input(T["driver_no"], min_value=0, value=2, step=1)
month_days = st.number_input(T["month"], min_value=1, value=31, step=1)

if "prev_month" not in st.session_state:
    st.session_state["prev_month"] = month_days
if st.session_state["prev_month"] != month_days:
    old_month = st.session_state["prev_month"]
    for data_key in ["Dining (75%)_data", "Kitchen (25%)_data"]:
        if data_key in st.session_state:
            data = st.session_state[data_key]
            data.loc[data["Days"] == old_month, "Days"] = month_days
            st.session_state[data_key] = data
    st.session_state["prev_month"] = month_days

driver_total = driver_amount * driver_count
reste = total_tips - driver_total
dining_pool = reste * 0.75
kitchen_pool = reste * 0.25

st.write(f"{T['driver_total']}: {driver_total:.2f}")
st.write(f"{T['reste']}: {reste:.2f}")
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
            "Signature": [""] * len(names),
        })
    col1, col2 = st.columns(2)
    with col1:
        new_name = st.text_input(T["new_name"], key=title + "_new")
        if st.button(T["add"], key=title + "_add") and new_name:
            row = pd.DataFrame([{
                "EMPLOYEE NAME": new_name, "Days": month_days,
                "Half": False, "Advance": 0.0, "Signature": "",
            }])
            st.session_state[key] = pd.concat(
                [st.session_state[key], row], ignore_index=True)
            st.rerun()
    with col2:
        names_now = list(st.session_state[key]["EMPLOYEE NAME"])
        del_name = st.selectbox(T["del_name"], names_now,
                                key=title + "_del_name")
        if st.button(T["delete"], key=title + "_delete"):
            data = st.session_state[key]
            st.session_state[key] = data[
                data["EMPLOYEE NAME"] != del_name].reset_index(drop=True)
            st.rerun()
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
        df, num_rows="dynamic",
        key=title + str(month_days) + str(round(pool, 2)),
        disabled=["Amount", "Reste"],
    )
    new_data = edited[["EMPLOYEE NAME", "Days", "Half", "Advance", "Signature"]]
    if not new_data.equals(st.session_state[key]):
        st.session_state[key] = new_data
        st.rerun()
    st.write(f"{T['per_day']}: {per_day:.2f}")
    st.write(f"{T['per_person']}: {per_person_day:.2f}")
    st.write(f"{T['partial']}: {len(partial)} {T['jana']}, {T['jamma']} {partial_total:.2f}")
    st.write(f"{T['full_no']}: {full_count} {T['jana']}")
    st.success(f"{T['full_amt']}: {full_amount:.2f}")
    return df


saved_file = st.file_uploader(
    "Save गरेको Excel फेरि खोल्नुहोस् / Open saved Excel",
    type=["xlsx"],
)
if saved_file is not None:
    file_id = saved_file.name + str(saved_file.size)
    if st.session_state.get("loaded_file") != file_id:
        dining_saved = pd.read_excel(saved_file, sheet_name="Dining")
        kitchen_saved = pd.read_excel(saved_file, sheet_name="Kitchen")
        cols = ["EMPLOYEE NAME", "Days", "Half", "Advance", "Signature"]
        for saved in [dining_saved, kitchen_saved]:
            if "Signature" not in saved:
                saved["Signature"] = ""
        st.session_state["Dining (75%)_data"] = dining_saved[cols]
        st.session_state["Kitchen (25%)_data"] = kitchen_saved[cols]
        st.session_state["loaded_file"] = file_id
        st.rerun()

dining_df = hisab("Dining (75%)", dining_pool,
                  dining_staff, dining_days, dining_half)
kitchen_df = hisab("Kitchen (25%)", kitchen_pool,
                   kitchen_staff, [31] * len(kitchen_staff),
                   [False] * len(kitchen_staff))

paid_total = dining_df["Amount"].sum() + kitchen_df["Amount"].sum() + driver_total
difference = total_tips - paid_total
st.subheader("जम्मा हिसाब check / Total check")
st.write(f"Total tips: {total_tips:.2f}")
st.write(f"बाँडिएको जम्मा / Paid total: {paid_total:.2f}")
if abs(difference) < 0.01:
    st.success("हिसाब मिल्यो / Total matched")
else:
    st.error(f"फरक / Difference: {difference:.2f}")

excel_file = BytesIO()
with pd.ExcelWriter(excel_file, engine="openpyxl") as writer:
    dining_df.to_excel(writer, sheet_name="Dining", index=False)
    kitchen_df.to_excel(writer, sheet_name="Kitchen", index=False)

st.download_button(
    T["download"],
    data=excel_file.getvalue(),
    file_name="tips-" + month_name.replace(" ", "-") + ".xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
)


print_html = f"""
<html><head><meta charset="utf-8">
<style>
body {{ font-family: sans-serif; }}
table {{ border-collapse: collapse; width: 100%; margin-bottom: 24px; }}
th, td {{ border: 1px solid #999; padding: 6px; text-align: left; }}
</style></head><body>
<h2>{T['title']}</h2>
<p>{month_name} | {hisab_date}</p>
<p>Total tips: {total_tips:.2f} | Dining 75%: {dining_pool:.2f} |
Kitchen 25%: {kitchen_pool:.2f}</p>
<h3>Dining</h3>
{dining_df.to_html(index=False)}
<h3>Kitchen</h3>
{kitchen_df.to_html(index=False)}
<script>window.onload = function() {{ window.print(); }};</script>
</body></html>
"""

st.download_button(
    "Print गर्नुहोस् / Print",
    data=print_html,
    file_name="tips-print.html",
    mime="text/html",
)

st.subheader("कसले कति पाउँछ / Amount chart")
chart_data = pd.concat([dining_df, kitchen_df], ignore_index=True)
st.bar_chart(chart_data, x="EMPLOYEE NAME", y="Amount")
top = chart_data.loc[chart_data["Amount"].idxmax()]
low = chart_data.loc[chart_data["Amount"].idxmin()]
st.success(f"सबैभन्दा धेरै / Highest: {top['EMPLOYEE NAME']} - {top['Amount']:.2f}")
st.write(f"सबैभन्दा कम / Lowest: {low['EMPLOYEE NAME']} - {low['Amount']:.2f}")

st.subheader("नाम खोज्नुहोस् / Search name")
search = st.text_input("नाम लेख्नुहोस् / Type name")
if search:
    all_staff = pd.concat([dining_df, kitchen_df], ignore_index=True)
    found = all_staff[
        all_staff["EMPLOYEE NAME"].str.contains(
            search, case=False, na=False)
    ]
    if len(found) > 0:
        st.dataframe(found)
    else:
        st.write("नाम भेटिएन / Name not found")

st.subheader("औसत / Average")
st.write(f"जम्मा staff / Total staff: {len(chart_data)}")
st.write(f"औसत पाउने / Average amount: {chart_data['Amount'].mean():.2f}")
st.subheader("धेरै पाउने ५ जना / Top 5")
top5 = chart_data.sort_values("Amount", ascending=False).head(5)
st.dataframe(top5[["EMPLOYEE NAME", "Days", "Amount"]])
st.subheader("Full नगर्नेहरू / Partial staff")
partial_all = chart_data[chart_data["Days"] < month_days]
st.dataframe(partial_all[["EMPLOYEE NAME", "Days", "Amount"]])
csv_data = chart_data.to_csv(index=False)
st.download_button(
    "CSV download गर्नुहोस् / Download CSV",
    data=csv_data,
    file_name="tips.csv",
    mime="text/csv",
    st.subheader("Message बनाउनुहोस् / Make message")
message = f"{month_name} tips हिसाब\nTotal tips: {total_tips:.2f}\nDining 75%: {dining_pool:.2f}\nKitchen 25%: {kitchen_pool:.2f}"
st.text_area("Copy गरेर पठाउनुहोस् / Copy and send", message)
st.subheader("प्रतिशत / Percent")
if reste > 0:
    st.write(f"Dining: {dining_pool / reste * 100:.0f}%")
    st.write(f"Kitchen: {kitchen_pool / reste * 100:.0f}%")
)
