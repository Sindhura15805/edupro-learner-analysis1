import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# ------------------------------------------------------------
# EDUPRO - LEARNER ANALYSIS AND COURSE INSIGHTS
# ------------------------------------------------------------

st.set_page_config(
    page_title="EduPro | Learner Analysis and Course Insights",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ------------------------------------------------------------
# LAVENDER THEME
# ------------------------------------------------------------

LAVENDER = "#F4F0FA"
PALE_LAVENDER = "#E9E0F5"
SOFT_LAVENDER = "#D8C8EC"
DARK_PURPLE = "#4B326B"
ACCENT = "#A77BC7"
TEXT = "#30243D"
WHITE = "#FFFFFF"

st.markdown(
    f"""
    <style>
    .stApp {{
        background: {LAVENDER};
        color: {TEXT};
    }}

    [data-testid="stSidebar"] {{
        background: {PALE_LAVENDER};
    }}

    h1, h2, h3 {{
        color: {DARK_PURPLE};
    }}

    div[data-testid="stMetric"] {{
        background: {WHITE};
        border: 1px solid {SOFT_LAVENDER};
        padding: 16px;
        border-radius: 14px;
    }}

    .hero {{
        background: linear-gradient(110deg, {PALE_LAVENDER}, {WHITE});
        border: 1px solid {SOFT_LAVENDER};
        border-radius: 18px;
        padding: 26px 30px;
        margin-bottom: 20px;
    }}

    .hero h1 {{
        margin: 0;
        color: {DARK_PURPLE};
    }}

    .hero p {{
        color: {TEXT};
        margin-top: 8px;
    }}

    .stButton button, .stDownloadButton button {{
        background: {DARK_PURPLE};
        color: white;
        border-radius: 9px;
        border: 0;
    }}
    </style>
    """,
    unsafe_allow_html=True
)

st.markdown(
    """
    <div class="hero">
        <h1>EduPro — Learner Analysis and Course Insights</h1>
        <p>Interactive learner, course, enrollment and machine-learning insights</p>
    </div>
    """,
    unsafe_allow_html=True
)

# ------------------------------------------------------------
# DATA LOADING
# ------------------------------------------------------------

@st.cache_data
def load_data(file):

    users = pd.read_excel(file, sheet_name="Users")
    courses = pd.read_excel(file, sheet_name="Courses")
    transactions = pd.read_excel(file, sheet_name="Transactions")

    if "Category" in courses.columns and "CourseCategory" not in courses.columns:
        courses = courses.rename(
            columns={"Category": "CourseCategory"}
        )

    if "Category" in transactions.columns and "CourseCategory" not in transactions.columns:
        transactions = transactions.rename(
            columns={"Category": "CourseCategory"}
        )

    merged = transactions.merge(
        users,
        on="UserID",
        how="left"
    )

    merged = merged.merge(
        courses,
        on="CourseID",
        how="left",
        suffixes=("", "_Course")
    )

    for col in [
        "CourseName",
        "CourseCategory",
        "CourseLevel",
        "CourseType"
    ]:

        course_col = f"{col}_Course"

        if course_col in merged.columns:

            if col in merged.columns:
                merged[col] = merged[col].fillna(
                    merged[course_col]
                )
            else:
                merged[col] = merged[course_col]

            merged.drop(
                columns=[course_col],
                inplace=True
            )

    if "CourseCategory" not in merged.columns:
        merged["CourseCategory"] = "Unknown"

    if "CourseLevel" not in merged.columns:
        merged["CourseLevel"] = "Unknown"

    if "CourseType" not in merged.columns:
        merged["CourseType"] = "Unknown"

    if "CourseName" not in merged.columns:
        merged["CourseName"] = merged["CourseID"].astype(str)

    if "Age" in merged.columns:

        merged["Age"] = pd.to_numeric(
            merged["Age"],
            errors="coerce"
        )

        merged["AgeGroup"] = pd.cut(
            merged["Age"],
            bins=[0, 18, 25, 35, 45, 60, 120],
            labels=[
                "Under 18",
                "18–25",
                "26–35",
                "36–45",
                "46–60",
                "60+"
            ],
            include_lowest=True
        )

    else:
        merged["AgeGroup"] = "Unknown"

    if "TransactionDate" in merged.columns:

        merged["TransactionDate"] = pd.to_datetime(
            merged["TransactionDate"],
            errors="coerce"
        )

    return users, courses, transactions, merged


uploaded_file = st.sidebar.file_uploader(
    "Upload EduPro Excel workbook",
    type=["xlsx"]
)

default_file = "EduPro Online Platform.xlsx"

try:

    if uploaded_file is not None:

        users_raw, courses_raw, transactions_raw, data = load_data(
            uploaded_file
        )

    else:

        users_raw, courses_raw, transactions_raw, data = load_data(
            default_file
        )

except Exception as e:

    st.error(
        "Unable to load the workbook. Check that the Excel file contains "
        "Users, Courses and Transactions sheets, and that the file path is correct."
    )

    st.exception(e)
    st.stop()


# ------------------------------------------------------------
# COMMON HELPERS
# ------------------------------------------------------------

def values_for(frame, column):

    if column not in frame.columns:
        return []

    return sorted(
        frame[column].dropna().astype(str).unique().tolist()
    )


def safe_text(value):

    if pd.isna(value):
        return "Unknown"

    return str(value)


def course_catalog(frame):

    catalog_cols = [
        "CourseID",
        "CourseName",
        "CourseCategory",
        "CourseLevel",
        "CourseType"
    ]

    available = [
        c for c in catalog_cols
        if c in frame.columns
    ]

    catalog = frame[available].drop_duplicates(
        "CourseID"
    ).copy()

    for c in catalog_cols:

        if c not in catalog.columns:
            catalog[c] = "Unknown"

    return catalog[catalog_cols]


# ------------------------------------------------------------
# MAIN DASHBOARD FILTERS
# ------------------------------------------------------------

st.sidebar.title("Dashboard Filters")

st.sidebar.caption(
    "These filters update the analytics sections below."
)

age_options = values_for(data, "AgeGroup")
gender_options = values_for(data, "Gender")
category_options = values_for(data, "CourseCategory")
level_options = values_for(data, "CourseLevel")
type_options = values_for(data, "CourseType")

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

df = data.copy()

if "AgeGroup" in df.columns:

    df = df[
        df["AgeGroup"].astype(str).isin(selected_age)
    ]

if "Gender" in df.columns:

    df = df[
        df["Gender"].astype(str).isin(selected_gender)
    ]

df = df[
    df["CourseCategory"].astype(str).isin(selected_category)
]

df = df[
    df["CourseLevel"].astype(str).isin(selected_level)
]

df = df[
    df["CourseType"].astype(str).isin(selected_type)
]

if df.empty:

    st.warning(
        "No records match the selected dashboard filters. "
        "Please change the filters."
    )

    st.stop()


# ------------------------------------------------------------
# PLATFORM OVERVIEW
# ------------------------------------------------------------

st.header("Platform Overview")

total_enrollments = len(df)

unique_learners = (
    df["UserID"].nunique()
    if "UserID" in df.columns
    else 0
)

unique_courses = (
    df["CourseID"].nunique()
    if "CourseID" in df.columns
    else 0
)

avg_courses_per_learner = (

    df.groupby("UserID")["CourseID"].nunique().mean()

    if "UserID" in df.columns
    and "CourseID" in df.columns
    and unique_learners

    else 0
)

popular_category = (

    df["CourseCategory"].value_counts().idxmax()

    if not df["CourseCategory"].dropna().empty

    else "N/A"
)

k1, k2, k3, k4 = st.columns(4)

k1.metric(
    "Total Enrollments",
    f"{total_enrollments:,}"
)

k2.metric(
    "Unique Learners",
    f"{unique_learners:,}"
)

k3.metric(
    "Unique Courses",
    f"{unique_courses:,}"
)

k4.metric(
    "Avg. Unique Courses / Learner",
    f"{avg_courses_per_learner:.2f}"
)

st.info(
    f"Most popular category in the current dashboard selection: "
    f"**{popular_category}**"
)


# ------------------------------------------------------------
# LEARNER DEMOGRAPHICS
# ------------------------------------------------------------

st.header("Learner Demographics")

c1, c2 = st.columns(2)

if "AgeGroup" in df.columns:

    age_counts = (
        df.dropna(subset=["AgeGroup"])
        .groupby("AgeGroup", observed=False)["UserID"]
        .nunique()
        .reset_index(name="Learners")
    )

    age_counts["AgeGroup"] = age_counts["AgeGroup"].astype(str)

    with c1:

        st.subheader("Learners by Age Group")

        fig = px.bar(
            age_counts,
            x="AgeGroup",
            y="Learners",
            color="AgeGroup",
            title="Unique learners across age groups"
        )

        fig.update_layout(
            showlegend=False,
            plot_bgcolor=WHITE,
            paper_bgcolor=WHITE
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )


if "Gender" in df.columns:

    gender_counts = (
        df.groupby("Gender")["UserID"]
        .nunique()
        .reset_index(name="Learners")
    )

    with c2:

        st.subheader("Learners by Gender")

        fig = px.bar(
            gender_counts,
            x="Gender",
            y="Learners",
            color="Gender",
            title="Unique learners by gender"
        )

        fig.update_layout(
            showlegend=False,
            plot_bgcolor=WHITE,
            paper_bgcolor=WHITE
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )


# ------------------------------------------------------------
# AGE-WISE ENROLLMENT
# ------------------------------------------------------------

st.header("Age-wise Enrollment")

age_enroll = (
    df.groupby("AgeGroup", observed=False)
    .size()
    .reset_index(name="Enrollments")
)

age_enroll["AgeGroup"] = age_enroll["AgeGroup"].astype(str)

fig = px.bar(
    age_enroll,
    x="AgeGroup",
    y="Enrollments",
    color="AgeGroup",
    title="Enrollment count by age group"
)

fig.update_layout(
    showlegend=False,
    plot_bgcolor=WHITE,
    paper_bgcolor=WHITE
)

st.plotly_chart(
    fig,
    use_container_width=True
)


# ------------------------------------------------------------
# COURSE PREFERENCES
# ------------------------------------------------------------

st.header("Course Preferences")

c1, c2 = st.columns(2)

category_counts = (
    df["CourseCategory"]
    .value_counts()
    .reset_index()
)

category_counts.columns = [
    "CourseCategory",
    "Enrollments"
]

with c1:

    st.subheader("Course Category Preference")

    fig = px.bar(
        category_counts,
        x="CourseCategory",
        y="Enrollments",
        color="CourseCategory",
        title="Enrollments by category"
    )

    fig.update_layout(
        showlegend=False,
        plot_bgcolor=WHITE,
        paper_bgcolor=WHITE
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


level_counts = (
    df["CourseLevel"]
    .value_counts()
    .reset_index()
)

level_counts.columns = [
    "CourseLevel",
    "Enrollments"
]

with c2:

    st.subheader("Course Level Preference")

    fig = px.bar(
        level_counts,
        x="CourseLevel",
        y="Enrollments",
        color="CourseLevel",
        title="Enrollments by course level"
    )

    fig.update_layout(
        showlegend=False,
        plot_bgcolor=WHITE,
        paper_bgcolor=WHITE
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# ------------------------------------------------------------
# DEMOGRAPHIC COURSE PREFERENCES
# ------------------------------------------------------------

st.header("Demographic Course Preferences")

c1, c2 = st.columns(2)

age_category = df.pivot_table(
    index="AgeGroup",
    columns="CourseCategory",
    values="CourseID",
    aggfunc="count",
    fill_value=0,
    observed=False
)

with c1:

    st.subheader("Age Group vs Course Category")

    fig = px.imshow(
        age_category,
        aspect="auto",
        text_auto=True,
        title="Enrollment heatmap"
    )

    fig.update_layout(
        plot_bgcolor=WHITE,
        paper_bgcolor=WHITE
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


gender_level = (

    df.pivot_table(
        index="Gender",
        columns="CourseLevel",
        values="CourseID",
        aggfunc="count",
        fill_value=0
    )

    if "Gender" in df.columns

    else pd.DataFrame()
)

with c2:

    st.subheader("Gender vs Course Level")

    if not gender_level.empty:

        fig = px.imshow(
            gender_level,
            aspect="auto",
            text_auto=True,
            title="Enrollment heatmap"
        )

        fig.update_layout(
            plot_bgcolor=WHITE,
            paper_bgcolor=WHITE
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    else:

        st.write("Gender data is not available.")


# ------------------------------------------------------------
# LEARNER BEHAVIOR
# ------------------------------------------------------------

st.header("Learner Behavior")

if "UserID" in df.columns and "CourseID" in df.columns:

    learner_course_counts = (
        df.groupby("UserID")["CourseID"].nunique()
    )

    b1, b2, b3 = st.columns(3)

    b1.metric(
        "Average Courses per Learner",
        f"{learner_course_counts.mean():.2f}"
    )

    b2.metric(
        "Maximum Courses by One Learner",
        int(learner_course_counts.max())
        if not learner_course_counts.empty
        else 0
    )

    b3.metric(
        "Learners Enrolled in 2+ Courses",
        int((learner_course_counts >= 2).sum())
    )

    behavior_df = (
        learner_course_counts
        .reset_index(name="UniqueCourses")
    )

    fig = px.histogram(
        behavior_df,
        x="UniqueCourses",
        nbins=15,
        title="Distribution of unique courses per learner"
    )

    fig.update_layout(
        plot_bgcolor=WHITE,
        paper_bgcolor=WHITE
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# ------------------------------------------------------------
# ENROLLMENT TRENDS
# ------------------------------------------------------------

st.header("Enrollment Trends")

if (
    "TransactionDate" in df.columns
    and df["TransactionDate"].notna().any()
):

    monthly = df.dropna(
        subset=["TransactionDate"]
    ).copy()

    monthly["Month"] = (
        monthly["TransactionDate"]
        .dt.to_period("M")
        .astype(str)
    )

    monthly_counts = (
        monthly.groupby("Month")
        .size()
        .reset_index(name="Enrollments")
    )

    fig = px.line(
        monthly_counts,
        x="Month",
        y="Enrollments",
        markers=True,
        title="Monthly enrollment trend"
    )

    fig.update_layout(
        plot_bgcolor=WHITE,
        paper_bgcolor=WHITE
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

else:

    st.write(
        "Transaction date information is unavailable for trend analysis."
    )


# ------------------------------------------------------------
# LEARNER ENROLLMENT FREQUENCY
# ------------------------------------------------------------

st.header("Learner Enrollment Frequency")

if "UserID" in df.columns:

    frequency = (
        df["UserID"]
        .value_counts()
        .reset_index()
    )

    frequency.columns = [
        "UserID",
        "EnrollmentCount"
    ]

    frequency_summary = (
        frequency["EnrollmentCount"]
        .value_counts()
        .sort_index()
        .reset_index()
    )

    frequency_summary.columns = [
        "NumberOfEnrollments",
        "Learners"
    ]

    fig = px.bar(
        frequency_summary,
        x="NumberOfEnrollments",
        y="Learners",
        title="Learners grouped by enrollment frequency"
    )

    fig.update_layout(
        plot_bgcolor=WHITE,
        paper_bgcolor=WHITE
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# ------------------------------------------------------------
# COURSE ENROLLMENT DETAIL + CSV
# ------------------------------------------------------------

st.header("Course Enrollment Details")

course_detail = (
    df.groupby(
        [
            "CourseID",
            "CourseName",
            "CourseCategory",
            "CourseLevel",
            "CourseType"
        ],
        dropna=False
    )
    .size()
    .reset_index(name="Enrollments")
    .sort_values("Enrollments", ascending=False)
)

st.dataframe(
    course_detail,
    use_container_width=True,
    hide_index=True
)

st.download_button(
    "Download Course Enrollment Details (CSV)",
    data=course_detail.to_csv(index=False).encode("utf-8"),
    file_name="EduPro_Course_Enrollment_Details.csv",
    mime="text/csv"
)


# ------------------------------------------------------------
# MACHINE-LEARNING COURSE RECOMMENDATION
# ------------------------------------------------------------

st.header("Smart Course Recommendation System")

st.write(
    "Choose a learner to find courses related to their previous enrollments. "
    "The system uses TF-IDF text features and Cosine Similarity to rank related courses."
)

learner_ids = (
    sorted(data["UserID"].dropna().unique().tolist())
    if "UserID" in data.columns
    else []
)

catalog = course_catalog(courses_raw)

if not catalog.empty and "UserID" in data.columns:

    selected_learner = st.selectbox(
        "Select Learner ID",
        learner_ids,
        key="ml_learner"
    )

    catalog["CourseName"] = catalog["CourseName"].fillna(
        catalog["CourseID"].astype(str)
    )

    for col in [
        "CourseCategory",
        "CourseLevel",
        "CourseType"
    ]:

        catalog[col] = (
            catalog[col]
            .fillna("Unknown")
            .astype(str)
        )

    catalog["CourseFeatures"] = (
        catalog["CourseName"].astype(str)
        + " "
        + catalog["CourseCategory"].astype(str)
        + " "
        + catalog["CourseLevel"].astype(str)
        + " "
        + catalog["CourseType"].astype(str)
    )

    if len(catalog) >= 2:

        vectorizer = TfidfVectorizer(
            stop_words="english"
        )

        tfidf_matrix = vectorizer.fit_transform(
            catalog["CourseFeatures"]
        )

        similarity_matrix = cosine_similarity(
            tfidf_matrix
        )

        learner_rows = data[
            data["UserID"] == selected_learner
        ]

        enrolled_ids = (
            learner_rows["CourseID"]
            .dropna()
            .unique()
            .tolist()
        )

        enrolled_catalog_indices = catalog.index[
            catalog["CourseID"].isin(enrolled_ids)
        ].tolist()

        if enrolled_catalog_indices:

            learner_profile = similarity_matrix[
                enrolled_catalog_indices
            ].mean(axis=0)

            catalog["SimilarityScore"] = learner_profile

            catalog["RecommendationReason"] = (
                "Similar to your previous course interests"
            )

        else:

            popularity = data["CourseID"].value_counts()

            catalog["SimilarityScore"] = (
                catalog["CourseID"]
                .map(popularity)
                .fillna(0)
                .astype(float)
            )

            catalog["RecommendationReason"] = (
                "Popular course on the platform"
            )

        catalog = catalog[
            ~catalog["CourseID"].isin(enrolled_ids)
        ].copy()

        catalog = catalog.sort_values(
            "SimilarityScore",
            ascending=False
        ).head(10)

        if not catalog.empty:

            st.dataframe(
                catalog[
                    [
                        "CourseID",
                        "CourseName",
                        "CourseCategory",
                        "CourseLevel",
                        "CourseType",
                        "SimilarityScore",
                        "RecommendationReason"
                    ]
                ],
                use_container_width=True,
                hide_index=True
            )

            st.download_button(
                "Download Recommended Courses (CSV)",
                data=catalog.to_csv(index=False).encode("utf-8"),
                file_name=f"EduPro_Recommendations_{selected_learner}.csv",
                mime="text/csv"
            )

        else:

            st.info(
                "No un-enrolled courses are available to recommend."
            )

    else:

        st.info(
            "At least two courses are needed to generate similarity-based recommendations."
        )

else:

    st.info(
        "Course catalog or learner ID data is unavailable."
    )


# ------------------------------------------------------------
# BUSINESS RECOMMENDATION & IMPROVEMENT ADVISOR
# ------------------------------------------------------------

st.header("Business Recommendation & Improvement Advisor")

st.write(
    "Explore course demand with separate filters. These selections affect "
    "this advisor only and do not change the dashboard charts."
)

rec_age_options = values_for(data, "AgeGroup")
rec_gender_options = values_for(data, "Gender")
rec_category_options = values_for(data, "CourseCategory")
rec_level_options = values_for(data, "CourseLevel")
rec_type_options = values_for(data, "CourseType")

r1, r2, r3 = st.columns(3)

with r1:

    rec_age = st.multiselect(
        "Advisor Age Group",
        rec_age_options,
        default=rec_age_options,
        key="rec_age"
    )

    rec_gender = st.multiselect(
        "Advisor Gender",
        rec_gender_options,
        default=rec_gender_options,
        key="rec_gender"
    )

with r2:

    rec_category = st.multiselect(
        "Advisor Category",
        rec_category_options,
        default=rec_category_options,
        key="rec_category"
    )

    rec_level = st.multiselect(
        "Advisor Course Level",
        rec_level_options,
        default=rec_level_options,
        key="rec_level"
    )

with r3:

    rec_type = st.multiselect(
        "Advisor Course Type",
        rec_type_options,
        default=rec_type_options,
        key="rec_type"
    )

rec_df = data.copy()

if "AgeGroup" in rec_df.columns:

    rec_df = rec_df[
        rec_df["AgeGroup"].astype(str).isin(rec_age)
    ]

if "Gender" in rec_df.columns:

    rec_df = rec_df[
        rec_df["Gender"].astype(str).isin(rec_gender)
    ]

rec_df = rec_df[
    rec_df["CourseCategory"].astype(str).isin(rec_category)
]

rec_df = rec_df[
    rec_df["CourseLevel"].astype(str).isin(rec_level)
]

rec_df = rec_df[
    rec_df["CourseType"].astype(str).isin(rec_type)
]

if rec_df.empty:

    st.warning(
        "No advisor records match the selected filters."
    )

else:

    demand = (
        rec_df.groupby(
            [
                "CourseID",
                "CourseName",
                "CourseCategory",
                "CourseLevel",
                "CourseType"
            ],
            dropna=False
        )
        .size()
        .reset_index(name="Enrollments")
        .sort_values("Enrollments", ascending=False)
    )

    top_course = demand.iloc[0]
    least_course = demand.iloc[-1]

    d1, d2, d3 = st.columns(3)

    d1.metric(
        "Most Demanded Course",
        str(top_course["CourseName"])
    )

    d2.metric(
        "Most Demanded Enrollments",
        int(top_course["Enrollments"])
    )

    d3.metric(
        "Courses in Filtered Results",
        int(demand["CourseID"].nunique())
    )

    # --------------------------------------------------------
    # COURSE DEMAND CHART
    # --------------------------------------------------------

    st.subheader("Course Demand")

    fig = px.bar(
        demand.head(15),
        x="CourseName",
        y="Enrollments",
        color="CourseCategory",
        title="Most enrolled courses in advisor selection"
    )

    fig.update_layout(
        plot_bgcolor=WHITE,
        paper_bgcolor=WHITE,
        xaxis_tickangle=-35
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    # --------------------------------------------------------
    # MOST DEMANDED COURSE IMPROVEMENTS
    # --------------------------------------------------------

    st.subheader(
        "Most Demanded Course: Growth and Improvement Plan"
    )

    st.markdown(
        f"""
        **Course:** {top_course['CourseName']}

        **Category:** {top_course['CourseCategory']}

        **Enrollments:** {int(top_course['Enrollments'])}

        **Suggested improvements and growth actions**

        - Update the course content regularly to keep it current.
        - Add practical exercises, projects, quizzes, or real-world examples.
        - Create a beginner-to-advanced learning pathway or related follow-up course.
        - Collect learner feedback and use it to improve unclear or difficult topics.
        - Improve the course description, learning outcomes, and preview materials.
        - Monitor enrollment and learner feedback over time to check whether changes help.
        """
    )

    # --------------------------------------------------------
    # LEAST ENROLLED COURSE IMPROVEMENTS
    # --------------------------------------------------------

    st.subheader(
        "Least Enrolled Course: Improvement Plan"
    )

    st.markdown(
        f"""
        **Course:** {least_course['CourseName']}

        **Category:** {least_course['CourseCategory']}

        **Enrollments:** {int(least_course['Enrollments'])}

        **Suggested improvements**

        - Review the course title, description, and learning outcomes for clarity.
        - Improve visibility by placing it in relevant categories or learning paths.
        - Check whether the level or prerequisites are suitable for the target audience.
        - Add a short preview, sample lesson, or practical project to encourage enrollment.
        - Ask learners or instructors for feedback before making major changes.
        - Consider updating, combining, or repositioning the course if demand remains low.
        """
    )

    # --------------------------------------------------------
    # CATEGORY DEMAND VS COURSE SUPPLY
    # --------------------------------------------------------

    st.subheader(
        "Category Demand and Course Supply"
    )

    category_demand = (
        rec_df.groupby("CourseCategory")
        .size()
        .reset_index(name="Enrollments")
    )

    if "CourseCategory" in courses_raw.columns:

        category_supply = (
            courses_raw.groupby("CourseCategory")["CourseID"]
            .nunique()
            .reset_index(name="AvailableCourses")
        )

    elif "Category" in courses_raw.columns:

        category_supply = (
            courses_raw.groupby("Category")["CourseID"]
            .nunique()
            .reset_index(name="AvailableCourses")
        )

        category_supply = category_supply.rename(
            columns={"Category": "CourseCategory"}
        )

    else:

        category_supply = pd.DataFrame(
            columns=[
                "CourseCategory",
                "AvailableCourses"
            ]
        )

    category_analysis = category_demand.merge(
        category_supply,
        on="CourseCategory",
        how="left"
    )

    category_analysis["AvailableCourses"] = (
        category_analysis["AvailableCourses"].fillna(0)
    )

    category_analysis["EnrollmentsPerCourse"] = np.where(
        category_analysis["AvailableCourses"] > 0,
        category_analysis["Enrollments"]
        / category_analysis["AvailableCourses"],
        category_analysis["Enrollments"]
    )

    fig = px.bar(
        category_analysis,
        x="CourseCategory",
        y=["Enrollments", "AvailableCourses"],
        barmode="group",
        title="Category enrollments compared with course supply"
    )

    fig.update_layout(
        plot_bgcolor=WHITE,
        paper_bgcolor=WHITE
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    if not category_analysis.empty:

        opportunity = (
            category_analysis
            .sort_values(
                "EnrollmentsPerCourse",
                ascending=False
            )
            .iloc[0]
        )

        st.info(
            f"**Expansion opportunity:** {opportunity['CourseCategory']} "
            f"has the highest enrollment-to-course availability ratio "
            f"in the current advisor selection. Consider adding related "
            f"courses, advanced content, or a learning pathway while "
            f"checking learner feedback and platform capacity."
        )

    # --------------------------------------------------------
    # ADVISOR COURSE TABLE
    # --------------------------------------------------------

    st.subheader("Advisor Course Demand Table")

    st.dataframe(
        demand,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Download Advisor Course Demand (CSV)",
        data=demand.to_csv(index=False).encode("utf-8"),
        file_name="EduPro_Advisor_Course_Demand.csv",
        mime="text/csv"
    )


# ------------------------------------------------------------
# KEY INSIGHTS
# ------------------------------------------------------------

st.header("Key Insights")

insight_lines = [
    f"The current dashboard selection contains {len(df):,} enrollments.",
    f"It includes {df['UserID'].nunique():,} unique learners and {df['CourseID'].nunique():,} unique courses.",
    f"The most enrolled category in this selection is {popular_category}."
]

if "CourseName" in df.columns and not df.empty:

    most_enrolled = df["CourseName"].value_counts().idxmax()

    most_enrolled_count = int(
        df["CourseName"].value_counts().max()
    )

    insight_lines.append(
        f"The most enrolled course in this selection is "
        f"{most_enrolled} ({most_enrolled_count} enrollments)."
    )

for item in insight_lines:

    st.markdown(
        f"- {item}"
    )


# ------------------------------------------------------------
# STRATEGIC RECOMMENDATIONS
# ------------------------------------------------------------

st.header("Strategic Recommendations")

st.markdown(
    """
    - Use learner age, gender, and course preferences to design suitable course pathways.
    - Review course demand regularly and update high-demand courses with additional content.
    - Improve course descriptions, previews, and visibility for courses with low enrollment.
    - Use learner feedback to understand why some courses receive fewer enrollments.
    - Use machine-learning recommendations to help learners discover relevant courses.
    - Compare enrollment trends over time to support course planning and platform improvements.
    """
)


# ------------------------------------------------------------
# CONCLUSION
# ------------------------------------------------------------

st.header("Conclusion")

st.write(
    "EduPro — Learner Analysis and Course Insights combines learner, course, "
    "and transaction data to explore demographics, course preferences, and "
    "enrollment behavior through an interactive dashboard. It also uses TF-IDF "
    "and Cosine Similarity for content-based course recommendations and provides "
    "demand-based improvement suggestions to support better course planning."
)

st.caption(
    "EduPro | Learner Analysis and Course Insights"
)
