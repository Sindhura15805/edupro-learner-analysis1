import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="EduPro Dashboard", page_icon="🎓", layout="wide")

# ---------- DESIGN ----------
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg,#eaf2ff,#f3e8ff,#e0f7fa);
}
[data-testid="stSidebar"] {
    background: linear-gradient(180deg,#dce8ff,#eee3ff);
}
h1 {color:#263568;font-weight:800;}
h2,h3 {color:#394777;}
[data-testid="stMetric"] {
    background:rgba(255,255,255,.85);
    padding:18px;border-radius:15px;
    box-shadow:0 4px 15px rgba(70,80,130,.1);
}
div[data-testid="stPlotlyChart"] {
    background:rgba(255,255,255,.75);
    padding:10px;border-radius:15px;
}
.stButton button,.stDownloadButton button {
    background:linear-gradient(90deg,#667eea,#764ba2);
    color:white;border-radius:10px;
}
</style>
""", unsafe_allow_html=True)

st.title("🎓 EduPro")
st.subheader("Learner Analysis & Course Insights")
st.write("✨ Explore learner demographics, course preferences and enrollment patterns.")
st.divider()

# ---------- LOAD DATA ----------
@st.cache_data
def load_data():
    users = pd.read_excel("EduPro Online Platform.xlsx", sheet_name="Users")
    courses = pd.read_excel("EduPro Online Platform.xlsx", sheet_name="Courses")
    transactions = pd.read_excel("EduPro Online Platform.xlsx", sheet_name="Transactions")
    df = transactions.merge(users, on="UserID", how="left")
    df = df.merge(courses, on="CourseID", how="left")
    return users, courses, transactions, df

users, courses, transactions, df = load_data()

# ---------- AGE GROUP ----------
def age_group(age):
    if pd.isna(age): return "Unknown"
    if age < 18: return "<18"
    if age <= 25: return "18-25"
    if age <= 35: return "26-35"
    if age <= 45: return "36-45"
    return "45+"

df["AgeGroup"] = df["Age"].apply(age_group)
df["TransactionDate"] = pd.to_datetime(df["TransactionDate"], errors="coerce")

# ---------- SIDEBAR FILTERS ----------
st.sidebar.title("🎯 Dashboard Filters")

for col in ["AgeGroup", "Gender", "CourseCategory", "CourseLevel", "CourseType"]:
    options = df[col].dropna().unique().tolist()
    selected = st.sidebar.multiselect(col, options, default=options)
    df = df[df[col].isin(selected)]

# ---------- KPI OVERVIEW ----------
st.header("📊 Dashboard Overview")

total = len(df)
learners = df["UserID"].nunique()
avg_courses = df.groupby("UserID")["CourseID"].nunique().mean() if learners else 0
popular = df["CourseCategory"].mode()[0] if not df["CourseCategory"].mode().empty else "N/A"

c1, c2, c3, c4 = st.columns(4)
c1.metric("📚 Enrollments", total)
c2.metric("👥 Learners", learners)
c3.metric("🎯 Avg Courses", round(avg_courses, 2))
c4.metric("🔥 Popular Category", popular)

# ---------- DEMOGRAPHICS ----------
st.header("👥 Learner Demographics")
c1, c2 = st.columns(2)

with c1:
    age = df["AgeGroup"].value_counts().reset_index()
    age.columns = ["Age Group", "Count"]
    fig = px.pie(age, names="Age Group", values="Count",
                 title="Learners by Age Group", hole=.4,
                 color_discrete_sequence=px.colors.qualitative.Pastel)
    st.plotly_chart(fig, use_container_width=True)

with c2:
    gender = df["Gender"].value_counts().reset_index()
    gender.columns = ["Gender", "Count"]
    fig = px.bar(gender, x="Gender", y="Count", title="Gender Participation",
                 color="Gender", color_discrete_sequence=px.colors.qualitative.Set2)
    st.plotly_chart(fig, use_container_width=True)

# ---------- AGE-WISE ENROLLMENTS ----------
st.header("📈 Age-wise Enrollment Analysis")
age_data = df["AgeGroup"].value_counts().reset_index()
age_data.columns = ["Age Group", "Enrollments"]
fig = px.bar(age_data, x="Age Group", y="Enrollments",
             color="Age Group", title="Enrollments by Age Group",
             color_discrete_sequence=px.colors.qualitative.Pastel)
st.plotly_chart(fig, use_container_width=True)

# ---------- COURSE PREFERENCES ----------
st.header("📚 Course Preferences")
c1, c2 = st.columns(2)

with c1:
    cat = df["CourseCategory"].value_counts().reset_index()
    cat.columns = ["Category", "Enrollments"]
    fig = px.bar(cat, x="Category", y="Enrollments",
                 title="Category Popularity", color="Category",
                 color_discrete_sequence=px.colors.qualitative.Pastel)
    st.plotly_chart(fig, use_container_width=True)

with c2:
    level = df["CourseLevel"].value_counts().reset_index()
    level.columns = ["Level", "Enrollments"]
    fig = px.pie(level, names="Level", values="Enrollments",
                 title="Course Level Preference", hole=.4,
                 color_discrete_sequence=px.colors.qualitative.Set3)
    st.plotly_chart(fig, use_container_width=True)

# ---------- TOP COURSES ----------
st.header("🏆 Top 10 Courses")
top = df["CourseName"].value_counts().head(10).reset_index()
top.columns = ["Course", "Enrollments"]
fig = px.bar(top, x="Enrollments", y="Course", orientation="h",
             title="Most Popular Courses", color="Enrollments",
             color_continuous_scale="Purples")
st.plotly_chart(fig, use_container_width=True)

# ---------- HEATMAP ----------
st.header("🌈 Age Group vs Course Category")
heat = pd.crosstab(df["AgeGroup"], df["CourseCategory"])
fig = px.imshow(heat, text_auto=True, title="Learner Course Preferences",
                color_continuous_scale="Purples")
st.plotly_chart(fig, use_container_width=True)

# ---------- GENDER VS LEVEL ----------
st.header("⚖️ Gender vs Course Level")
gl = pd.crosstab(df["Gender"], df["CourseLevel"])
fig = px.bar(gl, barmode="group", title="Course Level by Gender",
             color_discrete_sequence=px.colors.qualitative.Pastel)
st.plotly_chart(fig, use_container_width=True)

# ---------- LEARNER BEHAVIOR ----------
st.header("🧠 Learner Behavior")
counts = df.groupby("UserID").size()
distinct = df.groupby("UserID")["CourseID"].nunique()

c1, c2, c3 = st.columns(3)
c1.metric("Avg Enrollments", round(counts.mean(), 2) if len(counts) else 0)
c2.metric("Max Enrollments", counts.max() if len(counts) else 0)
c3.metric("Learners with 2+ Courses", (distinct >= 2).sum())

# ---------- TOP LEARNERS ----------
st.header("🥇 Top 10 Learners")
top_users = df["UserID"].value_counts().head(10).reset_index()
top_users.columns = ["User ID", "Enrollments"]
fig = px.bar(top_users, x="User ID", y="Enrollments",
             title="Learners by Enrollment Count",
             color="Enrollments", color_continuous_scale="Blues")
st.plotly_chart(fig, use_container_width=True)

# ---------- MONTHLY TREND ----------
st.header("📅 Monthly Enrollment Trend")
monthly = df.dropna(subset=["TransactionDate"]).copy()
monthly["Month"] = monthly["TransactionDate"].dt.to_period("M").astype(str)
trend = monthly.groupby("Month").size().reset_index(name="Enrollments")
fig = px.line(trend, x="Month", y="Enrollments", markers=True,
              title="Monthly Enrollment Trend",
              color_discrete_sequence=["#764ba2"])
st.plotly_chart(fig, use_container_width=True)

# ---------- COURSE SUMMARY ----------
st.header("📋 Course Enrollment Summary")
summary = df.groupby(["CourseName", "CourseCategory", "CourseLevel"]).size()
summary = summary.reset_index(name="Enrollments")
st.dataframe(summary, use_container_width=True)

st.download_button("📥 Download Summary", summary.to_csv(index=False),
                   "EduPro_Summary.csv", "text/csv")

# ---------- RECOMMENDATIONS ----------
st.header("🎯 Personalized Course Recommendation")
if not df.empty:
    uid = st.selectbox("Select Learner", df["UserID"].dropna().unique())
    learner = df[df["UserID"] == uid]
    categories = learner["CourseCategory"].unique()
    enrolled = learner["CourseID"].unique()
    rec = courses[courses["CourseCategory"].isin(categories) &
                   ~courses["CourseID"].isin(enrolled)]

    if not rec.empty:
        st.success("✨ Recommended Courses")
        st.dataframe(rec[["CourseName", "CourseCategory", "CourseLevel"]],
                     use_container_width=True)
    else:
        st.info("No new recommendations available.")

# ---------- INSIGHTS ----------
st.header("💡 Key Insights")
st.info(f"""
📚 Total Enrollments: {total}
👥 Unique Learners: {learners}
🔥 Popular Category: {popular}
🎯 Average Courses per Learner: {round(avg_courses, 2)}
📈 Most Common Age Group: {df["AgeGroup"].mode()[0] if not df.empty else "N/A"}
🏆 Popular Course Level: {df["CourseLevel"].mode()[0] if not df.empty else "N/A"}
""")

# ---------- CONCLUSION ----------
st.divider()
st.header("🎓 Project Conclusion")
st.write("""
EduPro analyzes learner demographics, course preferences and enrollment trends.
It helps identify popular courses, understand learner behavior and suggest
personalized courses based on previous category preferences.
These insights can support better course planning and improve online learning.
""")

st.caption("EduPro | Learner Analysis & Course Insights")
