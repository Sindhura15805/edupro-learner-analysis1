import streamlit as st
import pandas as pd
import plotly.express as px

# ---------------- PAGE CONFIG ----------------
st.set_page_config(page_title="EduPro Learner Analysis", layout="wide")

# ---------------- CLASSY BACKGROUND ----------------
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #e8edf3, #f4f1ec, #e9e4ed);
}
[data-testid="stSidebar"] {
    background-color: #e5e9ef;
}
[data-testid="stMetric"] {
    background-color: rgba(255,255,255,0.85);
    padding: 16px;
    border-radius: 12px;
    border: 1px solid #dce1e8;
    box-shadow: 0 3px 10px rgba(40,50,65,0.05);
}
h1, h2, h3 {
    color: #26364a;
}
</style>
""", unsafe_allow_html=True)

# ---------------- TITLE ----------------
st.title("EduPro - Learner Analysis & Course Insights")
st.write("An interactive dashboard for learner demographics, course preferences, and enrollment patterns.")

# ---------------- LOAD DATA ----------------
@st.cache_data
def load_data():
    file = "EduPro Online Platform.xlsx"
    users = pd.read_excel(file, sheet_name="Users")
    courses = pd.read_excel(file, sheet_name="Courses")
    transactions = pd.read_excel(file, sheet_name="Transactions")

    df = transactions.merge(users, on="UserID")
    df = df.merge(courses, on="CourseID")

    df["TransactionDate"] = pd.to_datetime(
        df["TransactionDate"], errors="coerce"
    )

    def age_group(age):
        if pd.isna(age):
            return "Unknown"
        elif age < 18:
            return "<18"
        elif age <= 25:
            return "18-25"
        elif age <= 35:
            return "26-35"
        elif age <= 45:
            return "36-45"
        return "45+"

    df["AgeGroup"] = df["Age"].apply(age_group)
    return df, users, courses

df, users, courses = load_data()

# ---------------- SIDEBAR FILTERS ----------------
st.sidebar.header("Dashboard Filters")

age_options = sorted(df["AgeGroup"].dropna().unique())
gender_options = sorted(df["Gender"].dropna().unique())
category_options = sorted(df["CourseCategory"].dropna().unique())
level_options = sorted(df["CourseLevel"].dropna().unique())
type_options = sorted(df["CourseType"].dropna().unique())

age = st.sidebar.multiselect("Age Group", age_options, default=age_options)
gender = st.sidebar.multiselect("Gender", gender_options, default=gender_options)
category = st.sidebar.multiselect("Course Category", category_options, default=category_options)
level = st.sidebar.multiselect("Course Level", level_options, default=level_options)
ctype = st.sidebar.multiselect("Course Type", type_options, default=type_options)

data = df[
    df["AgeGroup"].isin(age) &
    df["Gender"].isin(gender) &
    df["CourseCategory"].isin(category) &
    df["CourseLevel"].isin(level) &
    df["CourseType"].isin(ctype)
]

if data.empty:
    st.warning("No data available for selected filters.")
    st.stop()

# ---------------- KPI OVERVIEW ----------------
st.header("Dashboard Overview")

total = len(data)
learners = data["UserID"].nunique()
avg_courses = data.groupby("UserID")["CourseID"].nunique().mean()
popular = data["CourseCategory"].value_counts().idxmax()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Enrollments", total)
c2.metric("Unique Learners", learners)
c3.metric("Avg Courses per Learner", round(avg_courses, 2))
c4.metric("Popular Category", popular)

# ---------------- DEMOGRAPHICS ----------------
st.header("Learner Demographics")

c1, c2 = st.columns(2)

age_data = data.groupby("AgeGroup")["UserID"].nunique().reset_index(name="Learners")
c1.plotly_chart(
    px.bar(age_data, x="AgeGroup", y="Learners", title="Learners by Age Group"),
    use_container_width=True
)

gender_data = data.groupby("Gender")["UserID"].nunique().reset_index(name="Learners")
c2.plotly_chart(
    px.pie(gender_data, names="Gender", values="Learners", title="Gender Participation"),
    use_container_width=True
)

# ---------------- AGE-WISE ENROLLMENTS ----------------
st.header("Age-wise Enrollment Analysis")

age_enroll = data.groupby("AgeGroup").size().reset_index(name="Enrollments")
st.plotly_chart(
    px.bar(age_enroll, x="AgeGroup", y="Enrollments", title="Enrollments by Age Group"),
    use_container_width=True
)

# ---------------- COURSE PREFERENCES ----------------
st.header("Course Preferences")

c1, c2 = st.columns(2)

cat_count = data["CourseCategory"].value_counts().reset_index()
cat_count.columns = ["Category", "Enrollments"]

c1.plotly_chart(
    px.bar(cat_count, x="Category", y="Enrollments", title="Category Popularity"),
    use_container_width=True
)

level_count = data["CourseLevel"].value_counts().reset_index()
level_count.columns = ["Level", "Enrollments"]

c2.plotly_chart(
    px.pie(level_count, names="Level", values="Enrollments",
           title="Course Level Preference"),
    use_container_width=True
)

# ---------------- TOP COURSES ----------------
st.header("Top 10 Courses")

top_courses = data["CourseName"].value_counts().head(10).reset_index()
top_courses.columns = ["CourseName", "Enrollments"]

st.plotly_chart(
    px.bar(top_courses, x="Enrollments", y="CourseName",
           orientation="h", title="Top Courses by Enrollment"),
    use_container_width=True
)

# ---------------- HEATMAP ----------------
st.header("Age Group vs Course Category")

heatmap = pd.crosstab(data["AgeGroup"], data["CourseCategory"])

st.plotly_chart(
    px.imshow(heatmap, text_auto=True, aspect="auto",
              title="Age vs Category Enrollment"),
    use_container_width=True
)

# ---------------- GENDER VS COURSE LEVEL ----------------
st.header("Gender vs Course Level")

gender_level = data.groupby(["Gender", "CourseLevel"]).size().reset_index(name="Enrollments")

st.plotly_chart(
    px.bar(gender_level, x="Gender", y="Enrollments",
           color="CourseLevel", barmode="group",
           title="Course Level by Gender"),
    use_container_width=True
)

# ---------------- LEARNER BEHAVIOR ----------------
st.header("Learner Behavior Metrics")

learner_counts = data.groupby("UserID")["CourseID"].nunique()

c1, c2, c3 = st.columns(3)
c1.metric("Average Courses", round(learner_counts.mean(), 2))
c2.metric("Maximum Courses", int(learner_counts.max()))
c3.metric("Learners with 2+ Courses", int((learner_counts >= 2).sum()))

# ---------------- TOP LEARNERS ----------------
st.subheader("Top 10 Learners by Enrollment")

top_learners = data.groupby("UserID").size().nlargest(10).reset_index(name="Enrollments")

st.plotly_chart(
    px.bar(top_learners, x="UserID", y="Enrollments",
           title="Top Learners by Enrollment"),
    use_container_width=True
)

# ---------------- MONTHLY TREND ----------------
st.header("Monthly Enrollment Trend")

monthly = data.dropna(subset=["TransactionDate"]).copy()
monthly["Month"] = monthly["TransactionDate"].dt.to_period("M").astype(str)

monthly_count = monthly.groupby("Month").size().reset_index(name="Enrollments")

st.plotly_chart(
    px.line(monthly_count, x="Month", y="Enrollments",
            markers=True, title="Monthly Enrollment Trend"),
    use_container_width=True
)

# ---------------- COURSE SUMMARY ----------------
st.header("Course Enrollment Summary")

summary = data.groupby(
    ["CourseName", "CourseCategory", "CourseLevel"]
).size().reset_index(name="Enrollments").sort_values("Enrollments", ascending=False)

st.dataframe(summary, use_container_width=True)

st.download_button(
    "Download Course Summary CSV",
    summary.to_csv(index=False),
    "EduPro_Course_Summary.csv",
    "text/csv"
)

# ---------------- PERSONALIZED RECOMMENDATION ----------------
st.header("Personalized Course Recommendation")

user_ids = data["UserID"].unique()
selected_user = st.selectbox("Select Learner ID", user_ids)

learner_data = data[data["UserID"] == selected_user]
learner_categories = learner_data["CourseCategory"].unique()
enrolled_courses = learner_data["CourseID"].unique()

recommendations = courses[
    courses["CourseCategory"].isin(learner_categories) &
    ~courses["CourseID"].isin(enrolled_courses)
]

if not recommendations.empty:
    st.write("Recommended courses based on the learner's previous course categories:")
    st.dataframe(recommendations, use_container_width=True)
else:
    st.info("No additional courses available in the learner's preferred categories.")

# ---------------- KEY INSIGHTS ----------------
st.header("Key Insights")

st.write(f"- Total enrollments: {total}")
st.write(f"- Unique learners: {learners}")
st.write(f"- Most popular category: {popular}")
st.write(f"- Average courses per learner: {round(avg_courses, 2)}")
st.write("- Recommendations are based on learners' previous course categories.")

# ---------------- CONCLUSION ----------------
st.header("Conclusion")

st.write("""
EduPro provides insights into learner demographics, course preferences,
and enrollment trends through interactive visualizations.

The dashboard supports course selection through a personalized
recommendation system based on previous course categories.
""")
