import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans

# -------------------- PAGE CONFIG --------------------
st.set_page_config(
    page_title="EduPro Learner Analytics",
    page_icon="🎓",
    layout="wide"
)

# -------------------- CLASSY LAVENDER THEME --------------------
LAVENDER = "#9B8AC4"
DARK_PURPLE = "#51446F"
PALE_LAVENDER = "#F3EFFA"
SOFT_LAVENDER = "#E6DDF4"
ACCENT = "#B7A5D8"

st.markdown(f"""
<style>
.block-container {{padding-top: 1.2rem; max-width: 1450px;}}
.stApp {{background: {PALE_LAVENDER};}}
[data-testid="stSidebar"] {{background: linear-gradient(180deg, #E9E1F4, #F5F1FA);}}
.hero {{
    padding: 1.35rem 1.6rem; border-radius: 16px; color: white;
    background: linear-gradient(110deg, {DARK_PURPLE}, {LAVENDER});
    margin-bottom: 1rem; box-shadow: 0 4px 14px rgba(81,68,111,.12);
}}
.hero h1 {{color:white; margin:0;}}
.hero p {{color:#F3EFFA; margin:.4rem 0 0;}}
h1, h2, h3 {{color: {DARK_PURPLE};}}
div[data-testid="stMetric"] {{
    background: white; border: 1px solid {SOFT_LAVENDER};
    padding: 14px; border-radius: 13px;
    box-shadow: 0 2px 8px rgba(81,68,111,.05);
}}
.stButton button, .stDownloadButton button {{
    background: {LAVENDER}; color: white; border-radius: 9px;
    border: 1px solid {LAVENDER};
}}
.stButton button:hover, .stDownloadButton button:hover {{
    background: {DARK_PURPLE}; color: white; border-color: {DARK_PURPLE};
}}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
<h1>🎓 EduPro — Learner Analysis and Course Insights</h1>
</div>
""", unsafe_allow_html=True)

# -------------------- LOAD DATA --------------------
@st.cache_data
def load_data():
    users = pd.read_excel("EduPro Online Platform.xlsx", sheet_name="Users")
    courses = pd.read_excel("EduPro Online Platform.xlsx", sheet_name="Courses")
    transactions = pd.read_excel("EduPro Online Platform.xlsx", sheet_name="Transactions")

    df = transactions.merge(users, on="UserID", how="left")
    df = df.merge(courses, on="CourseID", how="left")

    if "CourseCategory" not in df.columns and "Category" in df.columns:
        df["CourseCategory"] = df["Category"]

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

    if "Age" in df.columns:
        df["AgeGroup"] = pd.to_numeric(df["Age"], errors="coerce").apply(age_group)
    else:
        df["AgeGroup"] = "Unknown"

    if "TransactionDate" in df.columns:
        df["TransactionDate"] = pd.to_datetime(df["TransactionDate"], errors="coerce")

    return users, courses, transactions, df

try:
    users_raw, courses_raw, transactions_raw, data = load_data()
except Exception as e:
    st.error(
        "Could not load workbook. Make sure 'EduPro Online Platform.xlsx' "
        "is in the same folder as app.py and contains Users, Courses and Transactions sheets."
    )
    st.exception(e)
    st.stop()

# -------------------- SIDEBAR FILTERS --------------------
age_order = ["<18", "18-25", "26-35", "36-45", "45+", "Unknown"]
st.sidebar.header("🔎 Dashboard Filters")

ages = [x for x in age_order if x in data["AgeGroup"].dropna().unique()]
genders = sorted(data["Gender"].dropna().unique()) if "Gender" in data else []
categories = sorted(data["CourseCategory"].dropna().unique()) if "CourseCategory" in data else []
levels = sorted(data["CourseLevel"].dropna().unique()) if "CourseLevel" in data else []
types = sorted(data["CourseType"].dropna().unique()) if "CourseType" in data else []

age_f = st.sidebar.multiselect("Age Group", ages, default=ages)
gender_f = st.sidebar.multiselect("Gender", genders, default=genders)
cat_f = st.sidebar.multiselect("Course Category", categories, default=categories)
level_f = st.sidebar.multiselect("Course Level", levels, default=levels)
type_f = st.sidebar.multiselect("Course Type", types, default=types)

if not all([age_f, gender_f, cat_f, level_f, type_f]):
    st.warning("Select at least one value in every filter.")
    st.stop()

df = data[
    data["AgeGroup"].isin(age_f)
    & data["Gender"].isin(gender_f)
    & data["CourseCategory"].isin(cat_f)
    & data["CourseLevel"].isin(level_f)
    & data["CourseType"].isin(type_f)
].copy()

if df.empty:
    st.warning("No records match the selected filters. Please adjust the sidebar filters.")
    st.stop()

# -------------------- KPI OVERVIEW --------------------
enrollments = len(df)
learners = df["UserID"].nunique()
unique_courses_per_learner = df.groupby("UserID")["CourseID"].nunique()
avg_courses = unique_courses_per_learner.mean() if len(unique_courses_per_learner) else 0
popular_category = df["CourseCategory"].value_counts().idxmax()

st.subheader("📌 Platform Overview")
k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Enrollments", f"{enrollments:,}")
k2.metric("Unique Learners", f"{learners:,}")
k3.metric("Avg. Unique Courses / Learner", f"{avg_courses:.2f}")
k4.metric("Most Popular Category", str(popular_category))

st.caption(
    "Learners are unique people. Enrollments are course-registration records; "
    "one learner can have several enrollments."
)

# -------------------- LEARNER DEMOGRAPHICS --------------------
st.header("👥 Learner Demographics")
c1, c2 = st.columns(2)

with c1:
    d = (
        df.groupby("AgeGroup")["UserID"].nunique()
        .reindex([a for a in age_order if a in age_f], fill_value=0)
        .rename_axis("Age Group").reset_index(name="Unique Learners")
    )
    fig = px.bar(
        d, x="Age Group", y="Unique Learners", text="Unique Learners",
        title="Learners by Age Group", color_discrete_sequence=[LAVENDER]
    )
    st.plotly_chart(fig, use_container_width=True)

with c2:
    d = df.groupby("Gender")["UserID"].nunique().rename_axis("Gender").reset_index(name="Unique Learners")
    fig = px.bar(
        d, x="Gender", y="Unique Learners", text="Unique Learners",
        title="Gender Participation", color_discrete_sequence=[ACCENT]
    )
    st.plotly_chart(fig, use_container_width=True)

st.header("📈 Age-wise Enrollment")
d = (
    df.groupby("AgeGroup").size()
    .reindex([a for a in age_order if a in age_f], fill_value=0)
    .rename_axis("Age Group").reset_index(name="Enrollments")
)
fig = px.bar(
    d, x="Age Group", y="Enrollments", text="Enrollments",
    title="Enrollments Across Age Groups", color_discrete_sequence=[LAVENDER]
)
st.plotly_chart(fig, use_container_width=True)

# -------------------- COURSE PREFERENCES --------------------
st.header("📚 Course Preferences")
c1, c2 = st.columns(2)

with c1:
    d = df["CourseCategory"].value_counts().rename_axis("Course Category").reset_index(name="Enrollments")
    fig = px.bar(
        d, x="Enrollments", y="Course Category", orientation="h",
        title="Course Category Popularity", color_discrete_sequence=[LAVENDER]
    )
    st.plotly_chart(fig, use_container_width=True)

with c2:
    d = df["CourseLevel"].value_counts().rename_axis("Course Level").reset_index(name="Enrollments")
    fig = px.bar(
        d, x="Enrollments", y="Course Level", orientation="h",
        title="Course Level Preference", color_discrete_sequence=[ACCENT]
    )
    st.plotly_chart(fig, use_container_width=True)

# -------------------- DEMOGRAPHIC COURSE PREFERENCES --------------------
st.header("🔥 Demographic Course Preferences")
c1, c2 = st.columns(2)

with c1:
    d = pd.crosstab(df["AgeGroup"], df["CourseCategory"]).reindex(
        [a for a in age_order if a in age_f], fill_value=0
    )
    fig = px.imshow(
        d, text_auto=True, aspect="auto", title="Age Group vs Course Category",
        labels={"x": "Course Category", "y": "Age Group", "color": "Enrollments"},
        color_continuous_scale="Purples"
    )
    st.plotly_chart(fig, use_container_width=True)

with c2:
    d = pd.crosstab(df["Gender"], df["CourseLevel"]).reset_index()
    levels_for_chart = [x for x in d.columns if x != "Gender"]
    fig = px.bar(
        d, x="Gender", y=levels_for_chart, barmode="group",
        title="Gender vs Course Level", color_discrete_sequence=[LAVENDER, ACCENT, "#D6CBE8"]
    )
    st.plotly_chart(fig, use_container_width=True)

# -------------------- LEARNER BEHAVIOUR --------------------
st.header("📊 Learner Behavior")
counts = df.groupby("UserID").size()
unique_counts = df.groupby("UserID")["CourseID"].nunique()

a, b, c = st.columns(3)
a.metric("Average Enrollments / Learner", f"{counts.mean():.2f}" if len(counts) else "0")
b.metric("Maximum Enrollments by One Learner", f"{int(counts.max())}" if len(counts) else "0")
c.metric("Learners with 2+ Unique Courses", f"{int((unique_counts > 1).sum()):,}")

# -------------------- ENROLLMENT TRENDS & COURSE DETAIL --------------------
st.header("📅 Enrollment Trends")
if "TransactionDate" in df.columns and df["TransactionDate"].notna().any():
    monthly_df = df.dropna(subset=["TransactionDate"]).copy()
    monthly_df["Month"] = monthly_df["TransactionDate"].dt.to_period("M").dt.to_timestamp()
    monthly = monthly_df.groupby("Month").size().rename("Enrollments").reset_index()
    fig = px.line(
        monthly, x="Month", y="Enrollments", markers=True,
        title="Monthly Enrollment Trend", color_discrete_sequence=[LAVENDER]
    )
    fig.update_traces(line=dict(width=3))
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("Monthly trend is unavailable because the data has no valid transaction dates.")

freq = counts.value_counts().sort_index().rename_axis("Enrollments per Learner").reset_index(name="Number of Learners")
fig = px.bar(
    freq, x="Enrollments per Learner", y="Number of Learners",
    title="Learner Enrollment Frequency", color_discrete_sequence=[ACCENT]
)
st.plotly_chart(fig, use_container_width=True)

st.subheader("Course Enrollment Detail")
summary = (
    df.groupby(["CourseName", "CourseCategory", "CourseLevel", "CourseType"])
    .size().rename("Enrollments").reset_index()
    .sort_values("Enrollments", ascending=False)
)
st.dataframe(summary, use_container_width=True, hide_index=True)
st.download_button(
    "⬇️ Download course summary as CSV",
    summary.to_csv(index=False).encode("utf-8"),
    file_name="edupro_course_summary.csv",
    mime="text/csv"
)

# -------------------- ML-BASED BUSINESS RECOMMENDATIONS --------------------
st.header("🤖 ML-Based Business Recommendations")

st.write(
    "This system uses K-Means Clustering to group courses with similar "
    "characteristics and enrollment patterns. Based on the analysis, "
    "it provides recommendations to help platform owners improve "
    "course offerings and learner engagement."
)

# Build course-level data from the complete platform records.
business_courses = courses_raw.copy()

enrollment_counts = transactions_raw.groupby("CourseID").size().rename("EnrollmentCount")

business_courses = business_courses.merge(
    enrollment_counts,
    on="CourseID",
    how="left"
)

business_courses["EnrollmentCount"] = (
    business_courses["EnrollmentCount"].fillna(0).astype(int)
)

# Ensure required course columns exist.
business_columns = [
    "CourseName",
    "CourseCategory",
    "CourseLevel",
    "CourseType"
]

for col in business_columns:
    if col not in business_courses.columns:
        business_courses[col] = "Unknown"

    business_courses[col] = (
        business_courses[col].fillna("Unknown").astype(str)
    )

# -------------------- BUSINESS SUMMARY --------------------

total_business_courses = len(business_courses)
total_business_enrollments = int(
    business_courses["EnrollmentCount"].sum()
)

st.subheader("Business Overview")

st.write(f"Total Courses Available: {total_business_courses}")
st.write(f"Total Course Enrollments: {total_business_enrollments}")

if total_business_courses > 0:

    highest_enrollment = business_courses["EnrollmentCount"].max()

    popular_courses = business_courses[
        business_courses["EnrollmentCount"] == highest_enrollment
    ]

    popular_course_names = popular_courses["CourseName"].tolist()

    st.write(
        "**Highest Enrollment Course(s):** "
        + ", ".join(popular_course_names[:5])
    )

    if highest_enrollment > 0:

        st.success(
            "Business Recommendation: Consider expanding the "
            "popular course topics or introducing related courses "
            "to serve existing learner interest."
        )

    low_enrollment_courses = business_courses[
        business_courses["EnrollmentCount"] == 0
    ]

    if not low_enrollment_courses.empty:

        st.warning(
            f"{len(low_enrollment_courses)} course(s) have no recorded enrollments."
        )

        st.write(
            "**Business Recommendation:** Review course visibility, "
            "content descriptions, and promotional strategies for "
            "courses with no recorded enrollments."
        )

# -------------------- CATEGORY ANALYSIS --------------------

category_enrollment = business_courses.groupby(
    "CourseCategory"
)["EnrollmentCount"].sum()

if len(category_enrollment) > 0:

    popular_category_business = category_enrollment.idxmax()

    st.write(
        "**Most Popular Category:** "
        + str(popular_category_business)
    )

    st.info(
        "Business Recommendation: Consider developing more courses "
        "in the leading category while continuing to test learner "
        "interest in other categories."
    )

# -------------------- COURSE TYPE ANALYSIS --------------------

type_enrollment = business_courses.groupby(
    "CourseType"
)["EnrollmentCount"].sum()

if len(type_enrollment) > 0:

    popular_type = type_enrollment.idxmax()

    st.write(
        "**Course Type with Highest Enrollment:** "
        + str(popular_type)
    )

    st.write(
        "Business Recommendation: Review the enrollment patterns "
        "of different course types when planning future course "
        "offerings. Enrollment alone does not establish revenue "
        "or profitability."
    )

# -------------------- COURSE LEVEL ANALYSIS --------------------

level_enrollment = business_courses.groupby(
    "CourseLevel"
)["EnrollmentCount"].sum()

if len(level_enrollment) > 0:

    popular_level_business = level_enrollment.idxmax()

    st.write(
        "**Course Level with Highest Enrollment:** "
        + str(popular_level_business)
    )

    st.write(
        "Business Recommendation: Consider adding courses at the "
        "popular level and creating clear learning pathways "
        "between beginner, intermediate, and advanced courses "
        "where applicable."
    )

# -------------------- MACHINE LEARNING: K-MEANS --------------------

st.subheader("Machine Learning Analysis")

# Create numeric and categorical features for clustering.
ml_features = business_courses[
    ["EnrollmentCount", "CourseCategory", "CourseLevel", "CourseType"]
].copy()

# Convert categorical features into numerical values.
encoded_features = pd.get_dummies(
    ml_features,
    columns=["CourseCategory", "CourseLevel", "CourseType"],
    dtype=int
)

# Standardize features.
scaler = StandardScaler()

scaled_features = scaler.fit_transform(encoded_features)

# K-Means needs at least two course records to create meaningful clusters.
if len(business_courses) >= 3:

    number_of_clusters = min(3, len(business_courses))

    kmeans_model = KMeans(
        n_clusters=number_of_clusters,
        random_state=42,
        n_init=10
    )

    business_courses["BusinessCluster"] = kmeans_model.fit_predict(
        scaled_features
    )

    cluster_summary = business_courses.groupby(
        "BusinessCluster"
    )["EnrollmentCount"].mean()

    high_performance_cluster = cluster_summary.idxmax()
    low_performance_cluster = cluster_summary.idxmin()

    st.write(
        f"K-Means grouped the courses into {number_of_clusters} "
        "clusters based on enrollment and course characteristics."
    )

    st.write(
        f"**Cluster {high_performance_cluster}:** "
        "Courses with the highest average enrollment in the identified groups."
    )

    st.write(
        f"**Cluster {low_performance_cluster}:** "
        "Courses with the lowest average enrollment in the identified groups."
    )

    high_cluster_courses = business_courses[
        business_courses["BusinessCluster"] == high_performance_cluster
    ]

    low_cluster_courses = business_courses[
        business_courses["BusinessCluster"] == low_performance_cluster
    ]

    high_cluster_categories = high_cluster_courses[
        "CourseCategory"
    ].value_counts()

    if len(high_cluster_categories) > 0:

        cluster_top_category = high_cluster_categories.idxmax()

        st.success(
            "Business Recommendation: Study the characteristics "
            "of higher-enrollment courses, especially in "
            f"{cluster_top_category}, when planning new offerings."
        )

    low_cluster_categories = low_cluster_courses[
        "CourseCategory"
    ].value_counts()

    if len(low_cluster_categories) > 0:

        cluster_low_category = low_cluster_categories.idxmax()

        st.warning(
            "Business Recommendation: Review the course content "
            "and visibility of lower-enrollment courses, especially "
            f"in {cluster_low_category}, before deciding whether "
            "to improve, promote, or discontinue them."
        )

    st.caption(
        "K-Means identifies groups of similar courses. The business "
        "recommendations are generated by interpreting the cluster "
        "results and enrollment patterns."
    )

else:

    st.info(
        "Machine Learning clustering requires at least three course "
        "records to form useful groups. The available course catalog "
        "is too small for this analysis."
    )

# -------------------- KEY INSIGHTS & RECOMMENDATIONS AT THE END --------------------
st.header("💡 Key Insights")
age_top = df["AgeGroup"].value_counts().idxmax()
cat_top = df["CourseCategory"].value_counts().idxmax()
level_top = df["CourseLevel"].value_counts().idxmax()
type_top = df["CourseType"].value_counts().idxmax()
course_top = df["CourseName"].value_counts().idxmax()

st.markdown(f"""
- **Largest learner age group:** {age_top}
- **Most popular course category:** {cat_top}
- **Most popular course level:** {level_top}
- **Most enrolled course type:** {type_top}
- **Top course by enrollment:** {course_top}
- **Unique learners in the current filter:** {learners:,}
- **Average unique courses per learner:** {avg_courses:.2f}
""")

st.header("🎯 Recommendations")
st.markdown(f"""
1. Review course availability and content in **{cat_top}**, the leading category in the selected data.
2. Make learning pathways clear around **{level_top}** courses and related next-level options.
3. Evaluate the learner experience for the most common age group, **{age_top}**, while avoiding assumptions that age causes course preference.
4. Review the balance of **{type_top}** enrollments alongside revenue and completion data before making pricing decisions.
5. Use personalized course suggestions to help learners discover courses they have not yet taken, based on their enrollment interests.
6. Continue monitoring enrollment trends as new transactions are added.
""")

st.info(
    "EduPro provides learner insights and personalized course recommendations based on learners’ existing enrollments. "
    "Recommendations help learners discover relevant courses they have not taken yet."
)

st.header("🏁 Conclusion")
st.write(
    "EduPro combines learner, course and transaction data to understand demographics, course preferences "
    "and enrollment behaviour. It presents descriptive insights through interactive charts and filters, "
    "and adds a personalized course discovery feature based on each learner's enrollment history."
)

st.caption("EduPro — Learner Analysis and Course Insights | Python · Pandas · Plotly Express · Streamlit")
