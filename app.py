import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="EduPro Analytics", layout="wide")

# ---------------- PROFESSIONAL THEME ----------------
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg,#e9edf3,#f7f5f0,#eae5ef);
}
[data-testid="stSidebar"] {
    background: #e2e7ee;
}
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}
[data-testid="stMetric"] {
    background: rgba(255,255,255,0.88);
    padding: 20px;
    border-radius: 14px;
    border: 1px solid #d9dfe7;
    box-shadow: 0 4px 12px rgba(40,50,65,0.06);
}
h1,h2,h3 {
    color: #26364a;
}
</style>
""", unsafe_allow_html=True)

# ---------------- HEADER ----------------
st.title("EduPro")
st.subheader("Learner Analysis & Course Insights")
st.caption("Learning Analytics | Learner Demographics | Course Preferences")

# ---------------- DATA ----------------
@st.cache_data
def load_data():
    users = pd.read_excel("EduPro Online Platform.xlsx", sheet_name="Users")
    courses = pd.read_excel("EduPro Online Platform.xlsx", sheet_name="Courses")
    transactions = pd.read_excel("EduPro Online Platform.xlsx", sheet_name="Transactions")

    df = transactions.merge(users, on="UserID").merge(courses, on="CourseID")
    df["TransactionDate"] = pd.to_datetime(df["TransactionDate"], errors="coerce")

    def age_group(age):
        if pd.isna(age):
            return "Unknown"
        if age < 18:
            return "<18"
        if age <= 25:
            return "18-25"
        if age <= 35:
            return "26-35"
        if age <= 45:
            return "36-45"
        return "45+"

    df["AgeGroup"] = df["Age"].apply(age_group)
    return df, courses

df, courses = load_data()

# ---------------- FILTERS ----------------
st.sidebar.title("Dashboard Controls")

filters = {}
for col, label in [
    ("AgeGroup", "Age Group"),
    ("Gender", "Gender"),
    ("CourseCategory", "Course Category"),
    ("CourseLevel", "Course Level"),
    ("CourseType", "Course Type")
]:
    options = sorted(df[col].dropna().unique())
    filters[col] = st.sidebar.multiselect(label, options, default=options)

data = df.copy()
for col in filters:
    data = data[data[col].isin(filters[col])]

if data.empty:
    st.warning("No records found. Please adjust your filters.")
    st.stop()

# ---------------- OVERVIEW ----------------
st.header("Platform Overview")

total = len(data)
learners = data["UserID"].nunique()
avg_courses = data.groupby("UserID")["CourseID"].nunique().mean()
popular = data["CourseCategory"].value_counts().idxmax()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Enrollments", f"{total:,}")
c2.metric("Unique Learners", f"{learners:,}")
c3.metric("Avg. Courses per Learner", round(avg_courses, 2))
c4.metric("Leading Category", popular)

st.divider()

# ---------------- DEMOGRAPHICS ----------------
st.header("Learner Demographics")

c1, c2 = st.columns(2)

age_data = data.groupby("AgeGroup")["UserID"].nunique().reset_index(name="Learners")
c1.plotly_chart(px.bar(age_data, x="AgeGroup", y="Learners",
                       title="Learner Distribution by Age Group"),
                use_container_width=True)

gender_data = data.groupby("Gender")["UserID"].nunique().reset_index(name="Learners")
c2.plotly_chart(px.pie(gender_data, names="Gender", values="Learners",
                      title="Gender Participation"),
                use_container_width=True)

age_enroll = data.groupby("AgeGroup").size().reset_index(name="Enrollments")
st.plotly_chart(px.bar(age_enroll, x="AgeGroup", y="Enrollments",
                       title="Enrollment Distribution Across Age Groups"),
                use_container_width=True)

st.divider()

# ---------------- COURSE INSIGHTS ----------------
st.header("Course Insights")

c1, c2 = st.columns(2)

cat_count = data["CourseCategory"].value_counts().reset_index()
cat_count.columns = ["Category", "Enrollments"]
c1.plotly_chart(px.bar(cat_count, x="Category", y="Enrollments",
                       title="Popular Course Categories"),
                use_container_width=True)

level_count = data["CourseLevel"].value_counts().reset_index()
level_count.columns = ["Level", "Enrollments"]
c2.plotly_chart(px.pie(level_count, names="Level", values="Enrollments",
                      title="Course Level Preferences"),
                use_container_width=True)

top_courses = data["CourseName"].value_counts().head(10).reset_index()
top_courses.columns = ["CourseName", "Enrollments"]

st.plotly_chart(px.bar(top_courses, x="Enrollments", y="CourseName",
                       orientation="h", title="Top 10 Courses"),
                use_container_width=True)

st.divider()

# ---------------- HEATMAPS ----------------
st.header("Learner Preference Analysis")

c1, c2 = st.columns(2)

age_category = pd.crosstab(data["AgeGroup"], data["CourseCategory"])
c1.plotly_chart(px.imshow(age_category, text_auto=True, aspect="auto",
                          title="Age Group vs Course Category"),
                use_container_width=True)

gender_level = data.groupby(["Gender", "CourseLevel"]).size().reset_index(name="Enrollments")
c2.plotly_chart(px.bar(gender_level, x="Gender", y="Enrollments",
                       color="CourseLevel", barmode="group",
                       title="Gender vs Course Level"),
                use_container_width=True)

st.divider()

# ---------------- LEARNER BEHAVIOR ----------------
st.header("Learner Behavior")

counts = data.groupby("UserID")["CourseID"].nunique()

c1, c2, c3 = st.columns(3)
c1.metric("Average Courses", round(counts.mean(), 2))
c2.metric("Maximum Courses", int(counts.max()))
c3.metric("Learners with 2+ Courses", int((counts >= 2).sum()))

top_learners = data.groupby("UserID").size().nlargest(10).reset_index(name="Enrollments")

st.plotly_chart(px.bar(top_learners, x="UserID", y="Enrollments",
                       title="Top 10 Learners by Enrollment"),
                use_container_width=True)

st.divider()

# ---------------- ENROLLMENT TREND ----------------
st.header("Enrollment Trends")

monthly = data.dropna(subset=["TransactionDate"]).copy()
monthly["Month"] = monthly["TransactionDate"].dt.to_period("M").astype(str)
monthly_count = monthly.groupby("Month").size().reset_index(name="Enrollments")

st.plotly_chart(px.line(monthly_count, x="Month", y="Enrollments",
                        markers=True, title="Monthly Enrollment Trend"),
                use_container_width=True)

st.divider()

# ---------------- COURSE SUMMARY ----------------
st.header("Course Enrollment Summary")

summary = data.groupby(["CourseName", "CourseCategory", "CourseLevel"]).size()
summary = summary.reset_index(name="Enrollments").sort_values("Enrollments", ascending=False)

st.dataframe(summary, use_container_width=True, hide_index=True)

st.download_button("Download Summary CSV", summary.to_csv(index=False),
                   "EduPro_Summary.csv", "text/csv")

# ---------------- PERSONALIZED RECOMMENDATION ----------------
st.header("Personalized Course Recommendations")
st.caption("Recommendations based on the learner's previously enrolled course categories.")

user_ids = data["UserID"].unique()
selected_user = st.selectbox("Choose a Learner", user_ids)

learner = data[data["UserID"] == selected_user]
learner_categories = learner["CourseCategory"].unique()
enrolled = learner["CourseID"].unique()

recommendations = courses[
    courses["CourseCategory"].isin(learner_categories) &
    ~courses["CourseID"].isin(enrolled)
]

if not recommendations.empty:
    st.success("Recommended courses for this learner")
    st.dataframe(recommendations, use_container_width=True, hide_index=True)
else:
    st.info("No additional courses found in the learner's preferred categories.")

# ---------------- INSIGHTS ----------------
st.header("Key Insights")

st.write(f"**Total Enrollments:** {total:,}")
st.write(f"**Unique Learners:** {learners:,}")
st.write(f"**Most Popular Category:** {popular}")
st.write(f"**Average Courses per Learner:** {avg_courses:.2f}")

st.divider()

# ---------------- CONCLUSION ----------------
st.header("Conclusion")
st.write("""
EduPro transforms learner and course data into meaningful insights through
interactive visualizations. It helps analyze learner demographics, identify
popular courses, understand enrollment patterns, and provide category-based
personalized course recommendations.
""")
