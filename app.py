import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="EduPro Learner Analysis", layout="wide")
st.title("EduPro - Learner Analysis and Course Insights")


# LOAD DATA
@st.cache_data
def load_data():
    users = pd.read_excel("EduPro Online Platform.xlsx", sheet_name="Users")
    courses = pd.read_excel("EduPro Online Platform.xlsx", sheet_name="Courses")
    transactions = pd.read_excel("EduPro Online Platform.xlsx", sheet_name="Transactions")

    data = pd.merge(transactions, users, on="UserID", how="left")
    data = pd.merge(data, courses, on="CourseID", how="left")
    return data, users, courses, transactions


data, users, courses, transactions = load_data()


# AGE GROUP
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


data["AgeGroup"] = data["Age"].apply(age_group)
data["TransactionDate"] = pd.to_datetime(data["TransactionDate"], errors="coerce")


# FILTERS
st.sidebar.header("Filters")
df = data.copy()

filters = {
    "AgeGroup": "Age Group",
    "Gender": "Gender",
    "CourseCategory": "Course Category",
    "CourseLevel": "Course Level",
    "CourseType": "Course Type"
}

for column, label in filters.items():
    selected = st.sidebar.multiselect(label, data[column].dropna().unique())
    if selected:
        df = df[df[column].isin(selected)]


# CHART FUNCTION
def show_chart(chart, title):
    st.plotly_chart(chart, use_container_width=True)


# DASHBOARD
if df.empty:
    st.warning("No data available for selected filters.")

else:
    st.header("Dashboard Overview")

    learners = df.groupby("UserID")["CourseID"].nunique()

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Enrollments", len(df))
    c2.metric("Unique Learners", df["UserID"].nunique())
    c3.metric("Average Courses per Learner", round(learners.mean(), 2))
    c4.metric("Popular Category", df["CourseCategory"].mode()[0])


    # LEARNER DEMOGRAPHICS
    st.header("Learner Demographics")

    age_counts = df.groupby("AgeGroup")["UserID"].nunique().reset_index(name="Learners")
    show_chart(px.bar(age_counts, x="AgeGroup", y="Learners", title="Learners by Age Group"), "Age")

    gender_counts = df.groupby("Gender")["UserID"].nunique().reset_index(name="Learners")
    show_chart(px.pie(gender_counts, names="Gender", values="Learners", title="Gender Participation"), "Gender")


    # AGE-WISE ENROLLMENTS
    st.header("Age-wise Enrollment Analysis")

    age_enrollments = df["AgeGroup"].value_counts().reset_index(name="Enrollments")
    show_chart(px.bar(age_enrollments, x="AgeGroup", y="Enrollments", title="Enrollments Across Age Groups"), "Age Enrollments")


    # COURSE PREFERENCES
    st.header("Course Preferences")

    category_counts = df["CourseCategory"].value_counts().reset_index(name="Enrollments")
    show_chart(px.bar(category_counts, x="CourseCategory", y="Enrollments", title="Course Category Popularity"), "Category")

    level_counts = df["CourseLevel"].value_counts().reset_index(name="Enrollments")
    show_chart(px.pie(level_counts, names="CourseLevel", values="Enrollments", title="Course Level Preference"), "Level")


    # TOP COURSES
    st.header("Top 10 Courses by Enrollment")

    top_courses = df.groupby("CourseName").size().reset_index(name="Enrollments")
    top_courses = top_courses.nlargest(10, "Enrollments")
    show_chart(px.bar(top_courses, x="CourseName", y="Enrollments", title="Top 10 Popular Courses"), "Courses")


    # AGE VS CATEGORY
    st.header("Age Group vs Course Category")

    heatmap = pd.crosstab(df["AgeGroup"], df["CourseCategory"])
    show_chart(px.imshow(heatmap, text_auto=True, title="Age Group vs Course Category"), "Heatmap")


    # GENDER VS COURSE LEVEL
    st.header("Gender vs Course Level")

    gender_level = pd.crosstab(df["Gender"], df["CourseLevel"])
    show_chart(px.bar(gender_level, barmode="group", title="Gender-wise Course Level Preference"), "Gender Level")


    # LEARNER BEHAVIOR
    st.header("Learner Behavior Analysis")

    c1, c2, c3 = st.columns(3)
    c1.metric("Average Enrollments", round(learners.mean(), 2))
    c2.metric("Maximum Enrollments", learners.max())
    c3.metric("Learners with 2+ Courses", (learners >= 2).sum())


    # TOP LEARNERS
    st.header("Top 10 Learners by Enrollment Count")

    top_learners = learners.reset_index(name="Enrollments").nlargest(10, "Enrollments")
    show_chart(px.bar(top_learners, x="UserID", y="Enrollments", title="Top 10 Learners"), "Learners")


    # MONTHLY TREND
    st.header("Monthly Enrollment Trend")

    monthly = df.dropna(subset=["TransactionDate"]).copy()
    monthly["Month"] = monthly["TransactionDate"].dt.to_period("M").astype(str)
    monthly_counts = monthly.groupby("Month").size().reset_index(name="Enrollments")

    show_chart(px.line(monthly_counts, x="Month", y="Enrollments", markers=True, title="Monthly Enrollment Trend"), "Monthly")


    # COURSE SUMMARY
    st.header("Course Enrollment Summary")

    summary = df.groupby(["CourseName", "CourseCategory", "CourseLevel"]).size().reset_index(name="Enrollments")
    summary = summary.sort_values("Enrollments", ascending=False)

    st.dataframe(summary, use_container_width=True)
    st.download_button("Download Course Summary", summary.to_csv(index=False), "course_summary.csv", "text/csv")


# PERSONALIZED RECOMMENDATION
st.header("Personalized Course Recommendation")

selected_user = st.selectbox("Select Learner ID", data["UserID"].dropna().unique())

user_courses = data[data["UserID"] == selected_user]
categories = user_courses["CourseCategory"].dropna().unique()

recommendations = data[data["CourseCategory"].isin(categories)]
recommendations = recommendations[~recommendations["CourseID"].isin(user_courses["CourseID"])]
recommendations = recommendations[["CourseName", "CourseCategory", "CourseLevel"]].drop_duplicates()

if recommendations.empty:
    st.info("No new recommendations available.")
else:
    st.dataframe(recommendations, use_container_width=True)


# DATA QUALITY
st.header("Data Quality Checks")

c1, c2, c3 = st.columns(3)
c1.metric("Missing Values in Users", users.isnull().sum().sum())
c2.metric("Missing Values in Courses", courses.isnull().sum().sum())
c3.metric("Missing Values in Transactions", transactions.isnull().sum().sum())

st.write("Duplicate Transactions:", transactions.duplicated().sum())


# KEY INSIGHTS
st.header("Key Insights")

st.write("Popular Category:", data["CourseCategory"].mode()[0])
st.write("Popular Course Level:", data["CourseLevel"].mode()[0])
st.write("Most Common Age Group:", data["AgeGroup"].mode()[0])
st.write("Total Learners:", data["UserID"].nunique())
st.write("Total Enrollments:", len(data))


# CONCLUSION
st.header("Conclusion")

st.write("""
EduPro analyzes learner demographics, course preferences, and enrollment patterns.
It combines Excel datasets using Python and Pandas and displays interactive charts
using Plotly Express and Streamlit. Personalized Course Recommendation suggests
new courses based on a learner's previous course categories.
""")
