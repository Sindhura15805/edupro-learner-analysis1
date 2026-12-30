import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="EduPro Learner Analytics",
    page_icon="🎓",
    layout="wide"
)

# ---------- DASHBOARD DESIGN ----------

st.markdown("""
<style>
.block-container {
    padding-top: 1.5rem;
    max-width: 1450px;
}
.stApp {
    background: linear-gradient(135deg, #eef3f8, #f5f3fa);
}
[data-testid="stSidebar"] {
    background: #e6ebf3;
}
[data-testid="stMetric"] {
    background: rgba(255,255,255,0.85);
    padding: 15px;
    border-radius: 12px;
    border: 1px solid #dce2ea;
}
h1 {
    color: #24364b;
}
h2, h3 {
    color: #34495e;
}
</style>
""", unsafe_allow_html=True)

# ---------- TITLE ----------

st.title("EduPro | Learner Analysis and Course Insights")
st.caption(
    "Descriptive analysis of learner demographics, course preferences "
    "and enrollment behaviour."
)
st.divider()

# ---------- LOAD DATA ----------

@st.cache_data
def load_data():
    users = pd.read_excel(
        "EduPro Online Platform.xlsx", sheet_name="Users"
    )
    courses = pd.read_excel(
        "EduPro Online Platform.xlsx", sheet_name="Courses"
    )
    transactions = pd.read_excel(
        "EduPro Online Platform.xlsx", sheet_name="Transactions"
    )

    df = transactions.merge(users, on="UserID", how="left")
    df = df.merge(courses, on="CourseID", how="left")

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
    df["TransactionDate"] = pd.to_datetime(
        df["TransactionDate"], errors="coerce"
    )

    return users, courses, transactions, df

try:
    users, courses, transactions, data = load_data()
except Exception as e:
    st.error(f"Unable to load Excel workbook: {e}")
    st.stop()

# ---------- SIDEBAR FILTERS ----------

age_order = ["<18", "18-25", "26-35", "36-45", "45+", "Unknown"]

st.sidebar.header("Dashboard Filters")

age_options = [a for a in age_order if a in data["AgeGroup"].unique()]

age_f = st.sidebar.multiselect(
    "Age Group", age_options, default=age_options
)

gender_options = sorted(data["Gender"].dropna().unique())
gender_f = st.sidebar.multiselect(
    "Gender", gender_options, default=gender_options
)

category_options = sorted(data["CourseCategory"].dropna().unique())
cat_f = st.sidebar.multiselect(
    "Course Category", category_options, default=category_options
)

level_options = sorted(data["CourseLevel"].dropna().unique())
level_f = st.sidebar.multiselect(
    "Course Level", level_options, default=level_options
)

type_options = sorted(data["CourseType"].dropna().unique())
type_f = st.sidebar.multiselect(
    "Course Type", type_options, default=type_options
)

if not all([age_f, gender_f, cat_f, level_f, type_f]):
    st.warning("Select at least one value in every filter.")
    st.stop()

df = data[
    data["AgeGroup"].isin(age_f) &
    data["Gender"].isin(gender_f) &
    data["CourseCategory"].isin(cat_f) &
    data["CourseLevel"].isin(level_f) &
    data["CourseType"].isin(type_f)
].copy()

if df.empty:
    st.warning("No records match the selected filters.")
    st.stop()

# ---------- OVERVIEW METRICS ----------

st.header("Dashboard Overview")

enrollments = len(df)
learners = df["UserID"].nunique()

unique_courses = df.groupby("UserID")["CourseID"].nunique()
avg_courses = unique_courses.mean() if len(unique_courses) else 0

popular_category = df["CourseCategory"].mode()[0]

c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Enrollments", f"{enrollments:,}")
c2.metric("Unique Learners", f"{learners:,}")
c3.metric("Avg. Courses per Learner", f"{avg_courses:.2f}")
c4.metric("Popular Category", popular_category)

st.caption(
    "Enrollments represent course registrations. "
    "One learner may have multiple enrollments."
)

# ---------- LEARNER DEMOGRAPHICS ----------

st.header("Learner Demographics")

c1, c2 = st.columns(2)

with c1:
    d = df.groupby("AgeGroup")["UserID"].nunique()
    d = d.reindex(age_order).dropna().rename_axis("Age Group")
    d = d.reset_index(name="Unique Learners")

    fig = px.bar(
        d, x="Age Group", y="Unique Learners",
        title="Learners by Age Group"
    )
    st.plotly_chart(fig, use_container_width=True)

with c2:
    d = df.groupby("Gender")["UserID"].nunique()
    d = d.rename_axis("Gender").reset_index(name="Unique Learners")

    fig = px.bar(
        d, x="Gender", y="Unique Learners",
        title="Gender Participation"
    )
    st.plotly_chart(fig, use_container_width=True)

# ---------- AGE-WISE ENROLLMENT ----------

st.header("Age-wise Enrollment")

d = df.groupby("AgeGroup").size()
d = d.reindex(age_order).dropna().rename_axis("Age Group")
d = d.reset_index(name="Enrollments")

fig = px.bar(
    d, x="Age Group", y="Enrollments",
    title="Enrollments Across Age Groups"
)
st.plotly_chart(fig, use_container_width=True)

# ---------- COURSE PREFERENCES ----------

st.header("Course Preferences")

c1, c2 = st.columns(2)

with c1:
    d = df["CourseCategory"].value_counts()
    d = d.rename_axis("Course Category").reset_index(name="Enrollments")

    fig = px.bar(
        d, x="Enrollments", y="Course Category",
        orientation="h", title="Course Category Popularity"
    )
    st.plotly_chart(fig, use_container_width=True)

with c2:
    d = df["CourseLevel"].value_counts()
    d = d.rename_axis("Course Level").reset_index(name="Enrollments")

    fig = px.bar(
        d, x="Enrollments", y="Course Level",
        orientation="h", title="Course Level Preference"
    )
    st.plotly_chart(fig, use_container_width=True)

# ---------- TOP COURSES ----------

st.header("Top 10 Courses")

d = df.groupby("CourseName").size()
d = d.sort_values(ascending=False).head(10).sort_values()
d = d.rename_axis("Course").reset_index(name="Enrollments")

fig = px.bar(
    d, x="Enrollments", y="Course",
    orientation="h", title="Top Courses by Enrollment"
)
st.plotly_chart(fig, use_container_width=True)

# ---------- DEMOGRAPHIC HEATMAP ----------

st.header("Demographic Course Preferences")

c1, c2 = st.columns(2)

with c1:
    d = pd.crosstab(df["AgeGroup"], df["CourseCategory"])
    d = d.reindex(age_order).dropna(how="all")

    fig = px.imshow(
        d, text_auto=True, aspect="auto",
        title="Age Group vs Course Category",
        labels={
            "x": "Course Category",
            "y": "Age Group",
            "color": "Enrollments"
        }
    )
    st.plotly_chart(fig, use_container_width=True)

with c2:
    d = pd.crosstab(df["Gender"], df["CourseLevel"])
    d = d.reset_index()

    levels = [x for x in d.columns if x != "Gender"]

    fig = px.bar(
        d, x="Gender", y=levels,
        barmode="group", title="Gender vs Course Level"
    )
    st.plotly_chart(fig, use_container_width=True)

# ---------- LEARNER BEHAVIOR ----------

st.header("Learner Behavior")

counts = df.groupby("UserID").size()
unique_counts = df.groupby("UserID")["CourseID"].nunique()

c1, c2, c3 = st.columns(3)

c1.metric(
    "Average Enrollments per Learner",
    f"{counts.mean():.2f}"
)
c2.metric(
    "Maximum Enrollments",
    int(counts.max())
)
c3.metric(
    "Learners with 2+ Courses",
    int((unique_counts > 1).sum())
)

d = counts.sort_values(ascending=False).head(10)
d = d.rename_axis("UserID").reset_index(name="Enrollments")

fig = px.bar(
    d, x="UserID", y="Enrollments",
    title="Top 10 Learners by Enrollment Count"
)
st.plotly_chart(fig, use_container_width=True)

# ---------- MONTHLY TREND ----------

st.header("Monthly Enrollment Trend")

monthly_df = df.dropna(subset=["TransactionDate"]).copy()

if not monthly_df.empty:
    monthly_df["Month"] = (
        monthly_df["TransactionDate"].dt.to_period("M").dt.to_timestamp()
    )

    monthly = monthly_df.groupby("Month").size()
    monthly = monthly.rename("Enrollments").reset_index()

    fig = px.line(
        monthly, x="Month", y="Enrollments",
        markers=True, title="Monthly Enrollment Trend"
    )
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("Monthly trend is unavailable for the selected records.")

# ---------- COURSE SUMMARY ----------

st.header("Course Enrollment Summary")

summary = df.groupby(
    ["CourseName", "CourseCategory", "CourseLevel", "CourseType"]
).size()

summary = summary.rename("Enrollments").reset_index()
summary = summary.sort_values("Enrollments", ascending=False)

st.dataframe(summary, use_container_width=True, hide_index=True)

st.download_button(
    "Download Course Summary CSV",
    summary.to_csv(index=False).encode("utf-8"),
    file_name="edupro_course_summary.csv",
    mime="text/csv"
)

# ---------- PERSONALIZED RECOMMENDATION ----------

st.header("Personalized Course Recommendation")

uid = st.selectbox("Select Learner User ID", df["UserID"].unique())

learner = df[df["UserID"] == uid]
categories = learner["CourseCategory"].unique()
enrolled = learner["CourseID"].unique()

recommendations = courses[
    courses["CourseCategory"].isin(categories) &
    ~courses["CourseID"].isin(enrolled)
]

if not recommendations.empty:
    st.write("Recommended courses based on previously enrolled categories")

    st.dataframe(
        recommendations[["CourseName", "CourseCategory", "CourseLevel"]],
        use_container_width=True,
        hide_index=True
    )
else:
    st.info("No new recommendations available.")

# ---------- KEY INSIGHTS ----------

st.header("Key Insights")

age_top = df["AgeGroup"].value_counts().idxmax()
cat_top = df["CourseCategory"].value_counts().idxmax()
level_top = df["CourseLevel"].value_counts().idxmax()

st.markdown(f"""
- **Highest enrollment age group:** {age_top}
- **Most popular course category:** {cat_top}
- **Most popular course level:** {level_top}
- **Unique learners:** {learners:,}
- **Total enrollments:** {enrollments:,}
""")

# ---------- CONCLUSION ----------

st.header("Conclusion")

st.write("""
EduPro combines learner, course and transaction data to understand
learner demographics, course preferences and enrollment behaviour.

The dashboard presents descriptive insights through interactive charts,
filters, a demographic heatmap and personalized course recommendations.

These insights can support course planning and help improve the
online learning experience.
""")

st.caption(
    "EduPro | Learner Analysis and Course Insights | "
    "Python, Pandas, Plotly Express and Streamlit"
)
