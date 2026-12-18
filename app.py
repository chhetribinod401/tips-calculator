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
                                  list(st.session_state[key]["Name"]),
                              key=title + "del")
        if st.button("नाम हटाउनुहोस्", key=title + "delete"):
            data = st.session_state[key]
            st.session_state[key] = data[data["Name"] != delete]
            st.rerun()
    df = st.session_state[key].copy()
    per_person = pool / days_month / len(df)
    df["Amount"] = df["Days"] * per_person
    df.loc[df["Half"], "Amount"] /= 2
    partial = df[df["Days"] < days_month]
    full = df[df["Days"] >= days_month]
    full_amount = (pool - partial["Amount"].sum()) / len(full)
    df.loc[df["Days"] >= days_month, "Amount"] = full_amount
    df["Reste"] = df["Amount"] - df["Advance"]
    edited = st.data_editor(df, num_rows="dynamic",
                            disabled=["Amount", "Reste"],
                            key=title + str(days_month) + str(pool))
    keep = edited[["Name", "Days", "Half", "Advance", "Signature"]]
    if not keep.equals(st.session_state[key]):
        st.session_state[key] = keep
        st.rerun()
    st.write(f"Full नगरेको: {len(partial)} जना")
    st.success(f"Full गर्ने {len(full)} जनाले पाउने: {full_amount:.2f}")
    return df


dining = hisab("Dining", dining_pool, dining_names, dining_days)
kitchen = hisab("Kitchen", kitchen_pool, kitchen_names,
                [31] * len(kitchen_names))
all_staff = pd.concat([dining, kitchen], ignore_index=True)

paid = dining["Amount"].sum() + kitchen["Amount"].sum() + driver * drivers
if abs(total - paid) < 0.01:
    st.success("हिसाब मिल्यो / Total matched")
else:
    st.error(f"फरक: {total - paid:.2f}")

st.subheader("कसले कति पाउँछ")
st.bar_chart(all_staff, x="Name", y="Amount")
top = all_staff.loc[all_staff["Amount"].idxmax()]
low = all_staff.loc[all_staff["Amount"].idxmin()]
st.write(f"सबैभन्दा धेरै: {top['Name']} - {top['Amount']:.2f}")
st.write(f"सबैभन्दा कम: {low['Name']} - {low['Amount']:.2f}")
st.write(f"औसत: {all_staff['Amount'].mean():.2f}")

st.subheader("नाम खोज्नुहोस्")
search = st.text_input("नाम लेख्नुहोस्")
if search:
    found = all_staff[all_staff["Name"].str.contains(
        search, case=False, na=False)]
    st.dataframe(found)

excel = BytesIO()
with pd.ExcelWriter(excel, engine="openpyxl") as writer:
    dining.to_excel(writer, sheet_name="Dining", index=False)
    kitchen.to_excel(writer, sheet_name="Kitchen", index=False)
st.download_button("Excel download", excel.getvalue(),
                   "tips-" + month.replace(" ", "-") + ".xlsx")
st.download_button("CSV download", all_staff.to_csv(index=False),
                   "tips.csv", "text/csv")
message = f"{month} tips\nTotal: {total:.2f}\nDining: {dining_pool:.2f}\nKitchen: {kitchen_pool:.2f}"
st.text_area("Message copy गर्नुहोस्", message) 
st.subheader("मिति / Date")
st.write(st.date_input("मिति छान्नुहोस्"))

st.subheader("प्रतिशत / Percent")
if reste > 0:
    st.write(f"Dining: {dining_pool / reste * 100:.0f}%")
    st.write(f"Kitchen: {kitchen_pool / reste * 100:.0f}%")

st.subheader("धेरै पाउने ५ जना / Top 5")
top5 = all_staff.sort_values("Amount", ascending=False).head(5)
st.dataframe(top5[["Name", "Days", "Amount"]])

st.subheader("Full नगर्नेहरू / Partial staff")
partial_all = all_staff[all_staff["Days"] < days_month]
st.dataframe(partial_all[["Name", "Days", "Amount"]])

st.subheader("Print / छाप्नुहोस्")
print_text = f"{month}\nTotal tips: {total:.2f}\n\n" + all_staff[["Name", "Days", "Amount", "Signature"]].to_string(index=False)
st.download_button("Print file download", print_text, "tips-print.txt")
st.subheader("जम्मा staff / Total staff")
st.write(f"Dining: {len(dining)} जना")
st.write(f"Kitchen: {len(kitchen)} जना")
st.write(f"जम्मा: {len(all_staff)} जना")
st.subheader("Advance जम्मा / Total advance")
st.write(f"{all_staff['Advance'].sum():.2f}")
st.write(f"बाँकी पाउने: {all_staff['Reste'].sum():.2f}")
st.subheader("Half staff")
half_staff = all_staff[all_staff["Half"]]
st.dataframe(half_staff[["Name", "Days", "Amount"]])
st.subheader("भाषा / Language")
language = st.selectbox("भाषा छान्नुहोस्", ["नेपाली", "English"])
if language == "नेपाली":
    st.write("नमस्ते, हिसाब तयार छ")
else:
    st.write("Hello, calculation is ready")
    st.subheader("Summary")
st.subheader("Summary")
col1, col2, col3 = st.columns(3)
col1.metric("Total tips", f"{total:.0f}")
col2.metric("Dining", f"{dining_pool:.0f}")
col3.metric("Kitchen", f"{kitchen_pool:.0f}")

if total == 0:
    st.warning("Total tips लेख्नुहोस् / Enter total tips")

st.subheader("Slider test")
slider_value = st.slider("एउटा संख्या छान्नुहोस्", 0, 100, 50)
st.write(f"तपाईंले छानेको: {slider_value}")

show_names = st.checkbox("नामहरू देखाउनुहोस्")
if show_names:
    st.write(list(all_staff["Name"]))

side = st.radio("कुन side हेर्ने?", ["Dining", "Kitchen"])
if side == "Dining":
    st.dataframe(dining[["Name", "Amount"]])
else:
    st.dataframe(kitchen[["Name", "Amount"]])

tab1, tab2 = st.tabs(["Dining", "Kitchen"])
with tab1:
    st.dataframe(dining)
with tab2:
    st.dataframe(kitchen)

with st.expander("सबै staff हेर्नुहोस्"):
    st.dataframe(all_staff)

st.subheader("Dining हिस्सा")
st.progress(0.75)
st.write("75%")

if st.button("हिसाब सकियो"):
    st.balloons()
    st.success("धन्यवाद!")

st.divider()
st.caption("Tips Auto हिसाब - Binod")

st.subheader("Line chart")
st.line_chart(all_staff, x="Name", y="Amount")

st.subheader("कम पाउने ५ जना")
low5 = all_staff.sort_values("Amount").head(5)
st.dataframe(low5[["Name", "Days", "Amount"]])

st.subheader("Full दिन काम गर्नेहरू")
full_staff = all_staff[all_staff["Days"] == days_month]
st.dataframe(full_staff[["Name", "Days", "Amount"]])
st.write(f"Full दिन काम गर्ने: {len(full_staff)} जना")
st.write(f"Full नगर्ने: {len(all_staff) - len(full_staff)} जना")
st.subheader("Driver जम्मा")
st.write(f"Driver जम्मा: {driver * drivers:.2f}")
st.subheader("आजको मिति")
import datetime
st.write(datetime.date.today())
st.subheader("Dining / Kitchen जम्मा")
st.write(f"Dining: {dining['Amount'].sum():.2f}")
st.write(f"Kitchen: {kitchen['Amount'].sum():.2f}")
st.subheader("रङीन box")
st.info("हिसाब तयार छ")
st.success("सबै मिल्यो")
st.subheader("ठूलो अक्षर")
st.markdown("# Tips हिसाब सकियो")
st.subheader("नामहरूको list")
for naam in all_staff["Name"]:
    st.write(naam)
    st.subheader("500 भन्दा धेरै पाउने")
dherai = all_staff[all_staff["Amount"] > 500]
st.dataframe(dherai[["Name", "Amount"]])
st.subheader("300 भन्दा कम पाउने")
kam = all_staff[all_staff["Amount"] < 300]
st.dataframe(kam[["Name", "Amount"]])
st.subheader("नाम अनुसार")
st.dataframe(all_staff.sort_values("Name")[["Name", "Amount"]])
st.subheader("Area chart")
st.area_chart(all_staff, x="Name", y="Amount")
st.subheader("Scatter chart")
st.scatter_chart(all_staff, x="Days", y="Amount")
st.subheader("Emoji")
st.write("🎉 धन्यवाद Binod")
st.subheader("Number box")
number = st.number_input("एउटा number लेख्नुहोस्", value=10)
st.write(number * 2)
st.subheader("नाम box")
my_name = st.text_input("तपाईंको नाम लेख्नुहोस्")
st.write(f"नमस्ते {my_name}")
st.subheader("Button")
if st.button("नमस्ते भन्नुहोस्"):
    st.write("नमस्ते Binod")
    st.subheader("छान्ने box")
choice = st.selectbox("एउटा छान्नुहोस्", ["Dining", "Kitchen", "Driver"])
st.write(choice)
st.subheader("समय")
st.time_input("समय छान्नुहोस्")
st.subheader("रङ छान्ने")
color = st.color_picker("रङ छान्नुहोस्")
st.write(color)
st.subheader("Toggle")
on = st.toggle("देखाउनुहोस्")
if on:
    st.write("देखियो")
st.subheader("Link")
st.link_button("GitHub खोल्नुहोस्", "https://github.com")
st.subheader("Snow")
if st.button("Snow देखाउनुहोस्"):
    st.snow()
st.subheader("Toast")
if st.button("Toast देखाउनुहोस्"):
    st.toast("हिसाब तयार छ")
    st.subheader("Code देखाउने")
st.code('print("नमस्ते")')
st.subheader("Error box")
st.error("यो error हो")
st.subheader("Staff संख्या आफै")
st.metric("Dining staff", len(dining))
st.metric("Kitchen staff", len(kitchen))
st.metric("जम्मा staff", len(all_staff))

