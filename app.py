import streamlit as st
import pandas as pd
import plotly.express as px

# ----------------------------------
# PAGE CONFIGURATION
# ----------------------------------

st.set_page_config(
    page_title="EduPro Learner Analysis",
    page_icon="🎓",
    layout="wide"
)

st.title("🎓 EduPro - Learner Analysis and Course Insights")
st.write("An interactive dashboard to analyze learner data and course enrollment.")

# ----------------------------------
# LOAD DATA
# ----------------------------------

file = "EduPro Online Platform.xlsx"

users = pd.read_excel(file, sheet_name="Users")
courses = pd.read_excel(file, sheet_name="Courses")
transactions = pd.read_excel(file, sheet_name="Transactions")

# ----------------------------------
# MERGE DATA
# ----------------------------------

df = pd.merge(transactions, users, on="UserID", how="left")
df = pd.merge(df, courses, on="CourseID", how="left")

# ----------------------------------
# DATA PREPROCESSING
# ----------------------------------

df["AgeGroup"] = pd.cut(
    df["Age"],
    bins=[0, 18, 25, 35, 45, 100],
    labels=["<18", "18-25", "26-35", "36-45", "45+"],
    right=False
)

df["AgeGroup"] = df["AgeGroup"].astype("object")
df["AgeGroup"] = df["AgeGroup"].fillna("Unknown")

if "TransactionDate" in df.columns:
    df["TransactionDate"] = pd.to_datetime(
        df["TransactionDate"],
        errors="coerce"
    )

# ----------------------------------
# SIDEBAR FILTERS
# ----------------------------------

st.sidebar.header("🔍 Filter Learners")

age_options = df["AgeGroup"].dropna().unique().tolist()
gender_options = df["Gender"].dropna().unique().tolist()
category_options = df["CourseCategory"].dropna().unique().tolist()
level_options = df["CourseLevel"].dropna().unique().tolist()
type_options = df["CourseType"].dropna().unique().tolist()

selected_age = st.sidebar.multiselect(
    "Age Group",
    age_options,
    default=age_options
)

selected_gender = st.sidebar.multiselect(
    "Gender",
    gender_options,
    default=gender_options
)

selected_category = st.sidebar.multiselect(
    "Course Category",
    category_options,
    default=category_options
)

selected_level = st.sidebar.multiselect(
    "Course Level",
    level_options,
    default=level_options
)

selected_type = st.sidebar.multiselect(
    "Course Type",
    type_options,
    default=type_options
)

# ----------------------------------
# APPLY FILTERS
# ----------------------------------

filtered_df = df[
    (df["AgeGroup"].isin(selected_age)) &
    (df["Gender"].isin(selected_gender)) &
    (df["CourseCategory"].isin(selected_category)) &
    (df["CourseLevel"].isin(selected_level)) &
    (df["CourseType"].isin(selected_type))
]

# ----------------------------------
# KEY METRICS
# ----------------------------------

st.subheader("📊 Dashboard Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Enrollments",
    len(filtered_df)
)

col2.metric(
    "Unique Learners",
    filtered_df["UserID"].nunique()
)

col3.metric(
    "Average Courses per Learner",
    round(
        filtered_df.groupby("UserID")["CourseID"].nunique().mean(),
        2
    ) if not filtered_df.empty else 0
)

col4.metric(
    "Most Popular Category",
    filtered_df["CourseCategory"].mode()[0]
    if not filtered_df.empty else "N/A"
)

# ----------------------------------
# AGE DEMOGRAPHICS
# ----------------------------------

st.subheader("👥 Learner Demographics")

age_data = filtered_df["AgeGroup"].value_counts().reset_index()
age_data.columns = ["AgeGroup", "Count"]

fig = px.bar(
    age_data,
    x="AgeGroup",
    y="Count",
    title="Learners by Age Group"
)

st.plotly_chart(fig, use_container_width=True)

# ----------------------------------
# GENDER PARTICIPATION
# ----------------------------------

gender_data = filtered_df["Gender"].value_counts().reset_index()
gender_data.columns = ["Gender", "Count"]

fig = px.pie(
    gender_data,
    names="Gender",
    values="Count",
    title="Gender Participation"
)

st.plotly_chart(fig, use_container_width=True)

# ----------------------------------
# AGE-WISE ENROLLMENTS
# ----------------------------------

fig = px.histogram(
    filtered_df,
    x="AgeGroup",
    color="CourseCategory",
    title="Age Group vs Course Enrollment"
)

st.plotly_chart(fig, use_container_width=True)

# ----------------------------------
# COURSE CATEGORY POPULARITY
# ----------------------------------

category_data = filtered_df["CourseCategory"].value_counts().reset_index()
category_data.columns = ["CourseCategory", "Enrollments"]

fig = px.bar(
    category_data,
    x="CourseCategory",
    y="Enrollments",
    title="Course Category Popularity"
)

st.plotly_chart(fig, use_container_width=True)

# ----------------------------------
# COURSE LEVEL ANALYSIS
# ----------------------------------

level_data = filtered_df["CourseLevel"].value_counts().reset_index()
level_data.columns = ["CourseLevel", "Enrollments"]

fig = px.bar(
    level_data,
    x="CourseLevel",
    y="Enrollments",
    title="Course Level Popularity"
)

st.plotly_chart(fig, use_container_width=True)

# ----------------------------------
# FREE VS PAID COURSES
# ----------------------------------

type_data = filtered_df["CourseType"].value_counts().reset_index()
type_data.columns = ["CourseType", "Enrollments"]

fig = px.pie(
    type_data,
    names="CourseType",
    values="Enrollments",
    title="Free vs Paid Course Enrollments"
)

st.plotly_chart(fig, use_container_width=True)

# ----------------------------------
# TOP 10 COURSES
# ----------------------------------

top_courses = (
    filtered_df["CourseName"]
    .value_counts()
    .head(10)
    .reset_index()
)

top_courses.columns = ["CourseName", "Enrollments"]

fig = px.bar(
    top_courses,
    x="CourseName",
    y="Enrollments",
    title="Top 10 Popular Courses"
)

st.plotly_chart(fig, use_container_width=True)

# ----------------------------------
# AGE GROUP VS CATEGORY HEATMAP
# ----------------------------------

heatmap_data = pd.crosstab(
    filtered_df["AgeGroup"],
    filtered_df["CourseCategory"]
)

fig = px.imshow(
    heatmap_data,
    text_auto=True,
    title="Age Group vs Course Category"
)

st.plotly_chart(fig, use_container_width=True)

# ----------------------------------
# GENDER VS COURSE LEVEL
# ----------------------------------

gender_level = pd.crosstab(
    filtered_df["Gender"],
    filtered_df["CourseLevel"]
)

fig = px.imshow(
    gender_level,
    text_auto=True,
    title="Gender vs Course Level"
)

st.plotly_chart(fig, use_container_width=True)

# ----------------------------------
# LEARNER BEHAVIOR
# ----------------------------------

learner_data = (
    filtered_df.groupby("UserID")["CourseID"]
    .nunique()
    .reset_index()
)

learner_data.columns = ["UserID", "CoursesEnrolled"]

fig = px.histogram(
    learner_data,
    x="CoursesEnrolled",
    title="Number of Courses per Learner"
)

st.plotly_chart(fig, use_container_width=True)

# ----------------------------------
# TOP LEARNERS
# ----------------------------------

top_learners = learner_data.sort_values(
    by="CoursesEnrolled",
    ascending=False
).head(10)

st.subheader("🏆 Top 10 Active Learners")
st.dataframe(top_learners)

# ----------------------------------
# AGE VS COURSE LEVEL
# ----------------------------------

age_level = pd.crosstab(
    filtered_df["AgeGroup"],
    filtered_df["CourseLevel"]
)

fig = px.bar(
    age_level,
    title="Age Group vs Course Level"
)

st.plotly_chart(fig, use_container_width=True)

# ----------------------------------
# MONTHLY ENROLLMENT TREND
# ----------------------------------

if "TransactionDate" in filtered_df.columns:

    monthly_data = filtered_df.dropna(
        subset=["TransactionDate"]
    ).copy()

    monthly_data["Month"] = monthly_data[
        "TransactionDate"
    ].dt.to_period("M").astype(str)

    monthly_count = (
        monthly_data.groupby("Month")
        .size()
        .reset_index(name="Enrollments")
    )

    fig = px.line(
        monthly_count,
        x="Month",
        y="Enrollments",
        markers=True,
        title="Monthly Enrollment Trend"
    )

    st.plotly_chart(fig, use_container_width=True)

# ----------------------------------
# SMART COURSE RECOMMENDATION
# ----------------------------------

st.subheader("🎯 Smart Course Recommendation")

if not filtered_df.empty:

    category_counts = filtered_df[
        "CourseCategory"
    ].value_counts()

    if not category_counts.empty:

        recommended_category = category_counts.idxmax()

        st.success(
            f"Recommended Course Category: {recommended_category}"
        )

        st.write(
            "This recommendation is based on the most popular "
            "course category among the selected learners."
        )

        recommended_courses = filtered_df[
            filtered_df["CourseCategory"] == recommended_category
        ]["CourseName"].value_counts().head(5)

        st.write("Top Courses in the Recommended Category:")

        st.dataframe(
            recommended_courses.reset_index()
        )

else:

    st.warning("No data available for the selected filters.")

# ----------------------------------
# INSIGHTS
# ----------------------------------

st.subheader("💡 Key Insights")

if not filtered_df.empty:

    st.write(
        "Total number of enrollments:",
        len(filtered_df)
    )

    st.write(
        "Most popular course category:",
        filtered_df["CourseCategory"].mode()[0]
    )

    st.write(
        "Most common learner age group:",
        filtered_df["AgeGroup"].mode()[0]
    )

    st.write(
        "Most popular course level:",
        filtered_df["CourseLevel"].mode()[0]
    )

# ----------------------------------
# CONCLUSION
# ----------------------------------

st.subheader("📝 Conclusion")

st.write(
    "EduPro helps analyze learner demographics, course preferences, "
    "and enrollment behavior using an interactive dashboard. "
    "The smart recommendation feature identifies popular course "
    "categories and suggests courses based on enrollment data. "
    "This can help online learning platforms understand learner "
    "interests and make better course-related decisions."
)

st.success("EduPro Dashboard Completed Successfully!")
