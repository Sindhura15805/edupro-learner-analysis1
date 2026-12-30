import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="EduPro Learner Analytics",
    page_icon="🎓",
    layout="wide"
)

st.markdown("""
<style>
.block-container {
    padding-top: 1.2rem;
    max-width: 1450px;
}
.hero {
    padding: 1.25rem 1.5rem;
    border-radius: 15px;
    color: white;
    background: linear-gradient(110deg,#14213d,#176b78);
    margin-bottom: 1rem;
}
.hero h1 {
    color: white;
    margin: 0;
}
.hero p {
    color: #e2edf5;
    margin: .35rem 0 0;
}
div[data-testid="stMetric"] {
    background: rgba(120,130,150,.08);
    padding: 12px;
    border-radius: 12px;
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
<h1>🎓 EduPro — Learner Analysis and Course Insights</h1>
<p>Descriptive analysis of learner demographics, course preferences and enrollment behaviour.</p>
</div>
""", unsafe_allow_html=True)

# LOAD AND PREPROCESS DATA

@st.cache_data
def load_data():
    users = pd.read_excel(
        "EduPro Online Platform.xlsx",
        sheet_name="Users"
    )

    courses = pd.read_excel(
        "EduPro Online Platform.xlsx",
        sheet_name="Courses"
    )

    transactions = pd.read_excel(
        "EduPro Online Platform.xlsx",
        sheet_name="Transactions"
    )

    df = transactions.merge(
        users, on="UserID", how="left"
    ).merge(
        courses, on="CourseID", how="left"
    )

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

    if "TransactionDate" in df.columns:
        df["TransactionDate"] = pd.to_datetime(
            df["TransactionDate"],
            errors="coerce"
        )

    return df, users, courses, transactions


try:
    data, users_raw, courses_raw, transactions_raw = load_data()
except Exception as e:
    st.error(f"Could not load workbook: {e}")
    st.stop()

# FILTERS

age_order = ["<18", "18-25", "26-35", "36-45", "45+", "Unknown"]

ages = [
    x for x in age_order
    if x in data["AgeGroup"].unique()
]

st.sidebar.header("🔎 Filters")

age_f = st.sidebar.multiselect(
    "Age Group", ages, default=ages
)

gender_options = sorted(data["Gender"].dropna().unique())

gender_f = st.sidebar.multiselect(
    "Gender", gender_options, default=gender_options
)

category_options = sorted(
    data["CourseCategory"].dropna().unique()
)

cat_f = st.sidebar.multiselect(
    "Course Category", category_options,
    default=category_options
)

level_options = sorted(
    data["CourseLevel"].dropna().unique()
)

level_f = st.sidebar.multiselect(
    "Course Level", level_options,
    default=level_options
)

type_options = sorted(
    data["CourseType"].dropna().unique()
)

type_f = st.sidebar.multiselect(
    "Course Type", type_options,
    default=type_options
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

# DASHBOARD METRICS

enrollments = len(df)
learners = df["UserID"].nunique()

unique_courses = df.groupby("UserID")["CourseID"].nunique()

avg_courses = (
    unique_courses.mean()
    if len(unique_courses) else 0
)

popular_category = df["CourseCategory"].value_counts().idxmax()

k1, k2, k3, k4 = st.columns(4)

k1.metric("Total Enrollments", f"{enrollments:,}")
k2.metric("Unique Learners", f"{learners:,}")
k3.metric("Avg. Courses / Learner", f"{avg_courses:.2f}")
k4.metric("Popular Category", str(popular_category))

st.caption(
    "Learners are unique people. Enrollments are course registration records."
)

# LEARNER DEMOGRAPHICS

st.header("👥 Learner Demographics")

c1, c2 = st.columns(2)

with c1:
    d = df.groupby("AgeGroup")["UserID"].nunique()
    d = d.reindex(ages, fill_value=0).rename_axis(
        "Age Group"
    ).reset_index(name="Unique Learners")

    fig = px.bar(
        d, x="Age Group", y="Unique Learners",
        text="Unique Learners",
        title="Learners by Age Group"
    )

    st.plotly_chart(fig, use_container_width=True)

with c2:
    d = df.groupby("Gender")["UserID"].nunique()
    d = d.rename_axis("Gender").reset_index(
        name="Unique Learners"
    )

    fig = px.bar(
        d, x="Gender", y="Unique Learners",
        text="Unique Learners",
        title="Gender Participation"
    )

    st.plotly_chart(fig, use_container_width=True)

# AGE-WISE ENROLLMENTS

st.header("📈 Age-wise Enrollment")

d = df.groupby("AgeGroup").size()
d = d.reindex(ages, fill_value=0).rename_axis(
    "Age Group"
).reset_index(name="Enrollments")

fig = px.bar(
    d, x="Age Group", y="Enrollments",
    text="Enrollments",
    title="Enrollments Across Age Groups"
)

st.plotly_chart(fig, use_container_width=True)

# COURSE PREFERENCES

st.header("📚 Course Preferences")

c1, c2 = st.columns(2)

with c1:
    d = df["CourseCategory"].value_counts()
    d = d.rename_axis("Course Category").reset_index(
        name="Enrollments"
    )

    fig = px.bar(
        d, x="Enrollments", y="Course Category",
        orientation="h",
        title="Course Category Popularity"
    )

    st.plotly_chart(fig, use_container_width=True)

with c2:
    d = df["CourseLevel"].value_counts()
    d = d.rename_axis("Course Level").reset_index(
        name="Enrollments"
    )

    fig = px.bar(
        d, x="Enrollments", y="Course Level",
        orientation="h",
        title="Course Level Preference"
    )

    st.plotly_chart(fig, use_container_width=True)

c1, c2 = st.columns(2)

with c1:
    d = df["CourseType"].value_counts()
    d = d.rename_axis("Course Type").reset_index(
        name="Enrollments"
    )

    fig = px.pie(
        d, names="Course Type", values="Enrollments",
        hole=.45,
        title="Free vs Paid Course Enrollment"
    )

    st.plotly_chart(fig, use_container_width=True)

with c2:
    d = df.groupby("CourseName").size()
    d = d.sort_values(ascending=False).head(10)
    d = d.sort_values().rename_axis(
        "Course"
    ).reset_index(name="Enrollments")

    fig = px.bar(
        d, x="Enrollments", y="Course",
        orientation="h",
        title="Top 10 Courses"
    )

    st.plotly_chart(fig, use_container_width=True)

# DEMOGRAPHIC COURSE PREFERENCES

st.header("🔥 Demographic Course Preferences")

c1, c2 = st.columns(2)

with c1:
    d = pd.crosstab(
        df["AgeGroup"], df["CourseCategory"]
    )

    d = d.reindex(ages, fill_value=0)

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
    d = pd.crosstab(
        df["Gender"], df["CourseLevel"]
    ).reset_index()

    levels = [x for x in d.columns if x != "Gender"]

    fig = px.bar(
        d, x="Gender", y=levels,
        barmode="group",
        title="Gender vs Course Level"
    )

    st.plotly_chart(fig, use_container_width=True)

# LEARNER BEHAVIOR

st.header("📊 Learner Behavior")

counts = df.groupby("UserID").size()

unique_counts = df.groupby("UserID")["CourseID"].nunique()

a, b, c = st.columns(3)

a.metric(
    "Average Enrollments / Learner",
    f"{counts.mean():.2f}"
)

b.metric(
    "Maximum Enrollments",
    int(counts.max())
)

c.metric(
    "Learners with 2+ Unique Courses",
    int((unique_counts > 1).sum())
)

d = counts.sort_values(ascending=False).head(10)
d = d.rename_axis("UserID").reset_index(
    name="Enrollments"
)

fig = px.bar(
    d, x="UserID", y="Enrollments",
    title="Top 10 Learners by Enrollment Count",
    text="Enrollments"
)

st.plotly_chart(fig, use_container_width=True)

d = pd.crosstab(
    df["AgeGroup"], df["CourseLevel"]
).reindex(ages, fill_value=0).reset_index()

levels = [x for x in d.columns if x != "AgeGroup"]

fig = px.bar(
    d, x="AgeGroup", y=levels,
    barmode="group",
    title="Course Level Preference by Age Group"
)

st.plotly_chart(fig, use_container_width=True)

# MONTHLY ENROLLMENT TREND

st.header("📅 Enrollment Trends")

if "TransactionDate" in df.columns and df["TransactionDate"].notna().any():

    monthly_df = df.dropna(
        subset=["TransactionDate"]
    ).copy()

    monthly_df["Month"] = monthly_df[
        "TransactionDate"
    ].dt.to_period("M").dt.to_timestamp()

    monthly = monthly_df.groupby("Month").size()
    monthly = monthly.rename(
        "Enrollments"
    ).reset_index()

    fig = px.line(
        monthly, x="Month", y="Enrollments",
        markers=True,
        title="Monthly Enrollment Trend"
    )

    st.plotly_chart(fig, use_container_width=True)

else:
    st.info("Monthly trend unavailable due to missing dates.")

freq = counts.value_counts().sort_index()
freq = freq.rename_axis(
    "Enrollments per Learner"
).reset_index(name="Number of Learners")

fig = px.bar(
    freq, x="Enrollments per Learner",
    y="Number of Learners",
    title="Learner Enrollment Frequency"
)

st.plotly_chart(fig, use_container_width=True)

# COURSE ENROLLMENT DETAILS

st.header("📋 Course Enrollment Details")

summary = df.groupby(
    ["CourseName", "CourseCategory", "CourseLevel", "CourseType"]
).size().rename("Enrollments").reset_index()

summary = summary.sort_values(
    "Enrollments", ascending=False
)

st.dataframe(
    summary, use_container_width=True,
    hide_index=True
)

st.download_button(
    "Download Course Summary as CSV",
    summary.to_csv(index=False).encode("utf-8"),
    file_name="edupro_course_summary.csv",
    mime="text/csv"
)

# NEW FEATURE 1: PERSONALIZED COURSE RECOMMENDATION

st.header("🎯 Personalized Course Recommendation")

user_id = st.selectbox(
    "Select Learner ID",
    sorted(data["UserID"].dropna().unique())
)

user_history = data[data["UserID"] == user_id]

interested_categories = user_history[
    "CourseCategory"
].dropna().unique()

enrolled_courses = user_history["CourseID"].unique()

recommendations = data[
    data["CourseCategory"].isin(interested_categories) &
    ~data["CourseID"].isin(enrolled_courses)
]

recommended_courses = recommendations[
    ["CourseName", "CourseCategory", "CourseLevel", "CourseType"]
].drop_duplicates().head(5)

if not recommended_courses.empty:
    st.write(
        "Recommended courses based on the learner's "
        "previous enrollment categories:"
    )
    st.dataframe(
        recommended_courses,
        use_container_width=True,
        hide_index=True
    )
else:
    st.info("No new courses available for recommendation.")

# NEW FEATURE 2: COURSE DIFFICULTY PROGRESSION

st.header("📈 Course Difficulty Progression")

level_order = ["Beginner", "Intermediate", "Advanced"]

user_levels = user_history["CourseLevel"].dropna().unique()

if any(level in user_levels for level in level_order):

    completed_level = max(
        [level_order.index(level)
         for level in user_levels
         if level in level_order]
    )

    if completed_level < len(level_order) - 1:

        next_level = level_order[completed_level + 1]

        st.success(
            f"Suggested learning pathway: {next_level}"
        )

        next_courses = data[
            data["CourseLevel"] == next_level
        ][["CourseName", "CourseCategory"]].drop_duplicates()

        st.dataframe(
            next_courses.head(5),
            use_container_width=True,
            hide_index=True
        )

    else:
        st.success(
            "The learner has enrolled in Advanced-level courses."
        )

else:
    st.info(
        "Course progression requires Beginner, Intermediate "
        "or Advanced course level labels."
    )

# NEW FEATURE 3: LEARNER ENGAGEMENT CLASSIFICATION

st.header("🏆 Learner Engagement Classification")

learner_counts = data.groupby("UserID")["CourseID"].nunique()

def engagement(count):
    if count == 1:
        return "Low Engagement"
    elif count <= 3:
        return "Moderate Engagement"
    else:
        return "High Enrollment Activity"

engagement_data = learner_counts.reset_index(
    name="Unique Courses"
)

engagement_data["Engagement"] = engagement_data[
    "Unique Courses"
].apply(engagement)

engagement_summary = engagement_data[
    "Engagement"
].value_counts().reset_index()

engagement_summary.columns = [
    "Engagement Category", "Learner Count"
]

fig = px.bar(
    engagement_summary,
    x="Engagement Category",
    y="Learner Count",
    color="Engagement Category",
    title="Learner Enrollment Activity"
)

st.plotly_chart(fig, use_container_width=True)

st.dataframe(
    engagement_data,
    use_container_width=True,
    hide_index=True
)

st.caption(
    "Classification is based on unique course enrollments, "
    "not course completion or time spent learning."
)

# DATA QUALITY CHECKS

st.header("🧹 Data Quality Checks")

st.write(
    "These checks identify missing values, duplicate rows "
    "and enrollment consistency issues."
)

with st.expander("View Data Quality Results"):

    user_missing = int(users_raw.isna().sum().sum())
    course_missing = int(courses_raw.isna().sum().sum())
    transaction_missing = int(
        transactions_raw.isna().sum().sum()
    )

    exact_dupes = int(
        transactions_raw.duplicated().sum()
    )

    q1, q2, q3, q4 = st.columns(4)

    q1.metric("Missing Values — Users", user_missing)
    q2.metric("Missing Values — Courses", course_missing)
    q3.metric("Missing Values — Transactions", transaction_missing)
    q4.metric("Duplicate Transaction Rows", exact_dupes)

    integrity = pd.DataFrame({
        "Check": [
            "Missing UserID",
            "Missing CourseID",
            "Unknown UserID",
            "Unknown CourseID"
        ],
        "Records Flagged": [
            transactions_raw["UserID"].isna().sum(),
            transactions_raw["CourseID"].isna().sum(),
            (~transactions_raw["UserID"].isin(
                users_raw["UserID"]
            ) & transactions_raw["UserID"].notna()).sum(),
            (~transactions_raw["CourseID"].isin(
                courses_raw["CourseID"]
            ) & transactions_raw["CourseID"].notna()).sum()
        ]
    })

    st.dataframe(
        integrity,
        use_container_width=True,
        hide_index=True
    )

# KEY INSIGHTS

st.header("💡 Key Insights")

age_top = df["AgeGroup"].value_counts().idxmax()
cat_top = df["CourseCategory"].value_counts().idxmax()
level_top = df["CourseLevel"].value_counts().idxmax()
type_top = df["CourseType"].value_counts().idxmax()

st.markdown(f"""
- **Highest enrollment age group:** {age_top}
- **Most popular course category:** {cat_top}
- **Most popular course level:** {level_top}
- **Most enrolled course type:** {type_top}
- **Unique learners in current filter:** {learners:,}
""")

# RECOMMENDATIONS

st.header("🎯 Platform Recommendations")

st.markdown(f"""
1. Review courses in **{cat_top}**, the leading category.
2. Improve learning pathways around **{level_top}** courses.
3. Compare **{type_top}** enrollments with revenue and completion data.
4. Investigate learner age and course category patterns.
5. Track enrollment trends over time.
6. Provide personalized course suggestions based on enrollment history.
""")

st.info(
    "EduPro is a descriptive analytics project. "
    "It identifies patterns but does not predict outcomes or prove causes."
)

# CONCLUSION

st.header("🏁 Conclusion")

st.write(
    "EduPro combines learner, course and transaction data "
    "to understand demographics, course preferences and "
    "enrollment behaviour. It provides interactive charts, "
    "filters, learner activity analysis, data quality checks "
    "and personalized course recommendations."
)

st.caption(
    "EduPro — Learner Analysis and Course Insights | "
    "Python · Pandas · Plotly Express · Streamlit"
)
