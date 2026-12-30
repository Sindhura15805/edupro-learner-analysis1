import streamlit as st
import pandas as pd
import plotly.express as px

# ==========================================================
# PAGE CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="EduPro | Learner Analytics",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================================
# PREMIUM MIDNIGHT AURORA BACKGROUND
# ==========================================================

st.markdown("""
<style>

.stApp {
    background:
        radial-gradient(
            circle at 85% 5%,
            rgba(105, 88, 190, 0.22),
            transparent 30%
        ),
        radial-gradient(
            circle at 5% 80%,
            rgba(34, 190, 170, 0.12),
            transparent 30%
        ),
        linear-gradient(
            135deg,
            #101426,
            #151A30,
            #101426
        );

    color: #F2F4FF;
}

/* Main content */

.block-container {
    padding-top: 1.5rem;
    max-width: 1500px;
}

/* Sidebar */

[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #171B35,
        #111629
    );

    border-right: 1px solid #303958;
}

/* Headings */

h1, h2, h3 {
    color: #F2F4FF !important;
}

/* Hero header */

.hero {
    background: linear-gradient(
        115deg,
        #202641,
        #29345C,
        #164C55
    );

    border: 1px solid #3B4569;
    border-radius: 22px;

    padding: 30px;
    margin-bottom: 25px;

    box-shadow:
        0 10px 35px rgba(0,0,0,0.20);
}

.hero h1 {
    color: #FFFFFF !important;
    font-size: 2.2rem;
    margin: 0;
}

.hero p {
    color: #C6D0EA;
    font-size: 1rem;
    margin-top: 10px;
}

.hero-label {
    color: #45E0C1;
    font-size: 0.75rem;
    letter-spacing: 3px;
    font-weight: bold;
    margin-bottom: 8px;
}

/* KPI Cards */

[data-testid="stMetric"] {
    background: linear-gradient(
        145deg,
        #202641,
        #1A2038
    );

    border: 1px solid #303958;
    border-radius: 16px;

    padding: 20px;

    box-shadow:
        0 6px 20px rgba(0,0,0,0.12);
}

[data-testid="stMetricLabel"] {
    color: #A6AEC8 !important;
}

[data-testid="stMetricValue"] {
    color: #F2F4FF !important;
}

[data-testid="stMetricDelta"] {
    color: #45E0C1 !important;
}

/* Chart Containers */

div[data-testid="stPlotlyChart"] {
    background: rgba(26, 32, 56, 0.65);

    border: 1px solid #303958;
    border-radius: 16px;

    padding: 8px;
}

/* Dataframe */

[data-testid="stDataFrame"] {
    border: 1px solid #303958;
    border-radius: 12px;
}

/* Buttons */

.stDownloadButton button {
    background: linear-gradient(
        100deg,
        #45E0C1,
        #73B9FF
    );

    color: #101426;
    font-weight: bold;

    border: none;
    border-radius: 10px;

    padding: 10px 20px;
}

/* Select boxes */

div[data-baseweb="select"] {
    border-radius: 10px;
}

/* Divider */

hr {
    border-color: #303958;
}

/* Caption */

.stCaption {
    color: #A6AEC8;
}

</style>
""", unsafe_allow_html=True)

# ==========================================================
# HERO SECTION
# ==========================================================

st.markdown("""
<div class="hero">

    <div class="hero-label">
        LEARNER INTELLIGENCE • COURSE INSIGHTS
    </div>

    <h1>🎓 EduPro Analytics</h1>

    <p>
        Explore learner demographics, understand course preferences,
        and discover meaningful enrollment patterns through data.
    </p>

</div>
""", unsafe_allow_html=True)

# ==========================================================
# LOAD EXCEL DATA
# ==========================================================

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
        users,
        on="UserID",
        how="left"
    )

    df = df.merge(
        courses,
        on="CourseID",
        how="left"
    )

    # Handle alternate category column name
    if "CourseCategory" not in df.columns and "Category" in df.columns:
        df["CourseCategory"] = df["Category"]

    # Age group calculation
    def age_group(age):

        if pd.isna(age):
            return "Unknown"

        if age < 18:
            return "Below 18"

        elif age <= 25:
            return "18-25"

        elif age <= 35:
            return "26-35"

        elif age <= 45:
            return "36-45"

        else:
            return "Above 45"

    if "Age" in df.columns:
        df["AgeGroup"] = df["Age"].apply(age_group)
    else:
        df["AgeGroup"] = "Unknown"

    # Convert date
    if "TransactionDate" in df.columns:

        df["TransactionDate"] = pd.to_datetime(
            df["TransactionDate"],
            errors="coerce"
        )

    # Ensure required columns exist
    required_columns = [
        "Gender",
        "CourseCategory",
        "CourseLevel",
        "CourseType"
    ]

    for col in required_columns:

        if col not in df.columns:
            df[col] = "Unknown"

    return users, courses, transactions, df


# ==========================================================
# LOAD DATA SAFELY
# ==========================================================

try:

    users, courses, transactions, data = load_data()

except Exception as e:

    st.error(
        f"Could not load Excel workbook: {e}"
    )

    st.info(
        "Ensure 'EduPro Online Platform.xlsx' "
        "is in the same folder as app.py."
    )

    st.stop()

# ==========================================================
# SIDEBAR FILTERS
# ==========================================================

st.sidebar.markdown("""
# 🎓 EduPro
### Analytics Dashboard
""")

st.sidebar.markdown("---")

st.sidebar.markdown(
    "### 🔎 Data Filters"
)

age_values = sorted(
    data["AgeGroup"].dropna().unique()
)

gender_values = sorted(
    data["Gender"].dropna().unique()
)

category_values = sorted(
    data["CourseCategory"].dropna().unique()
)

level_values = sorted(
    data["CourseLevel"].dropna().unique()
)

type_values = sorted(
    data["CourseType"].dropna().unique()
)

age_filter = st.sidebar.multiselect(
    "Age Group",
    age_values,
    default=age_values
)

gender_filter = st.sidebar.multiselect(
    "Gender",
    gender_values,
    default=gender_values
)

category_filter = st.sidebar.multiselect(
    "Course Category",
    category_values,
    default=category_values
)

level_filter = st.sidebar.multiselect(
    "Course Level",
    level_values,
    default=level_values
)

type_filter = st.sidebar.multiselect(
    "Course Type",
    type_values,
    default=type_values
)

# ==========================================================
# FILTER DATA
# ==========================================================

if not all([
    age_filter,
    gender_filter,
    category_filter,
    level_filter,
    type_filter
]):

    st.warning(
        "Please select at least one value in every filter."
    )

    st.stop()

df = data[
    data["AgeGroup"].isin(age_filter)
    &
    data["Gender"].isin(gender_filter)
    &
    data["CourseCategory"].isin(category_filter)
    &
    data["CourseLevel"].isin(level_filter)
    &
    data["CourseType"].isin(type_filter)
].copy()

if df.empty:

    st.warning(
        "No records match the selected filters."
    )

    st.stop()

# ==========================================================
# KPI METRICS
# ==========================================================

enrollments = len(df)

learners = df["UserID"].nunique()

unique_courses = df["CourseID"].nunique()

avg_courses = (
    df.groupby("UserID")["CourseID"].nunique().mean()
    if learners > 0
    else 0
)

popular_category = (
    df["CourseCategory"].value_counts().idxmax()
)

st.markdown("## ✨ Platform Overview")

st.caption(
    "A snapshot of learner activity and course participation."
)

k1, k2, k3, k4 = st.columns(4)

k1.metric(
    "Total Enrollments",
    f"{enrollments:,}"
)

k2.metric(
    "Unique Learners",
    f"{learners:,}"
)

k3.metric(
    "Unique Courses",
    f"{unique_courses:,}"
)

k4.metric(
    "Popular Category",
    str(popular_category)
)

st.caption(
    "Enrollment records represent course registrations. "
    "One learner may have multiple enrollments."
)

st.markdown("---")

# ==========================================================
# LEARNER DEMOGRAPHICS
# ==========================================================

st.header("👥 Learner Demographics")

c1, c2 = st.columns(2)

with c1:

    age_data = (
        df.groupby("AgeGroup")["UserID"]
        .nunique()
        .reset_index(name="Unique Learners")
    )

    fig = px.bar(
        age_data,
        x="AgeGroup",
        y="Unique Learners",
        text="Unique Learners",
        title="Learners by Age Group"
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

with c2:

    gender_data = (
        df.groupby("Gender")["UserID"]
        .nunique()
        .reset_index(name="Unique Learners")
    )

    fig = px.pie(
        gender_data,
        names="Gender",
        values="Unique Learners",
        hole=0.48,
        title="Learner Distribution by Gender"
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

# ==========================================================
# AGE-WISE ENROLLMENT
# ==========================================================

st.header("📈 Age-wise Enrollment")

age_enrollment = (
    df.groupby("AgeGroup")
    .size()
    .reset_index(name="Enrollments")
)

fig = px.bar(
    age_enrollment,
    x="AgeGroup",
    y="Enrollments",
    text="Enrollments",
    title="Enrollment Distribution Across Age Groups"
)

fig.update_layout(
    template="plotly_dark",
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)"
)

st.plotly_chart(
    fig,
    use_container_width=True
)

# ==========================================================
# COURSE PREFERENCES
# ==========================================================

st.header("📚 Course Preferences")

c1, c2 = st.columns(2)

with c1:

    category_data = (
        df["CourseCategory"]
        .value_counts()
        .reset_index()
    )

    category_data.columns = [
        "Course Category",
        "Enrollments"
    ]

    fig = px.bar(
        category_data,
        x="Enrollments",
        y="Course Category",
        orientation="h",
        title="Course Category Popularity"
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

with c2:

    level_data = (
        df["CourseLevel"]
        .value_counts()
        .reset_index()
    )

    level_data.columns = [
        "Course Level",
        "Enrollments"
    ]

    fig = px.bar(
        level_data,
        x="Enrollments",
        y="Course Level",
        orientation="h",
        title="Course Level Preference"
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

# ==========================================================
# COURSE TYPE ANALYSIS
# ==========================================================

st.header("🎯 Course Type Insights")

c1, c2 = st.columns(2)

with c1:

    type_data = (
        df["CourseType"]
        .value_counts()
        .reset_index()
    )

    type_data.columns = [
        "Course Type",
        "Enrollments"
    ]

    fig = px.pie(
        type_data,
        names="Course Type",
        values="Enrollments",
        hole=0.48,
        title="Course Type Distribution"
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

with c2:

    course_data = (
        df.groupby("CourseName")
        .size()
        .sort_values(ascending=False)
        .head(10)
        .sort_values()
        .reset_index(name="Enrollments")
    )

    course_data.columns = [
        "Course",
        "Enrollments"
    ]

    fig = px.bar(
        course_data,
        x="Enrollments",
        y="Course",
        orientation="h",
        title="Top 10 Courses by Enrollment"
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

# ==========================================================
# DEMOGRAPHIC COURSE PREFERENCES
# ==========================================================

st.header("🔥 Demographic Course Preferences")

c1, c2 = st.columns(2)

with c1:

    age_category = pd.crosstab(
        df["AgeGroup"],
        df["CourseCategory"]
    )

    fig = px.imshow(
        age_category,
        text_auto=True,
        aspect="auto",
        title="Age Group vs Course Category",
        labels={
            "x": "Course Category",
            "y": "Age Group",
            "color": "Enrollments"
        }
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

with c2:

    gender_level = pd.crosstab(
        df["Gender"],
        df["CourseLevel"]
    ).reset_index()

    levels = [
        col for col in gender_level.columns
        if col != "Gender"
    ]

    fig = px.bar(
        gender_level,
        x="Gender",
        y=levels,
        barmode="group",
        title="Gender vs Course Level"
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

# ==========================================================
# LEARNER BEHAVIOR
# ==========================================================

st.header("📊 Learner Behavior")

enrollment_counts = df.groupby("UserID").size()

unique_course_counts = (
    df.groupby("UserID")["CourseID"].nunique()
)

a, b, c = st.columns(3)

a.metric(
    "Average Enrollments per Learner",
    f"{enrollment_counts.mean():.2f}"
)

b.metric(
    "Maximum Enrollments by One Learner",
    int(enrollment_counts.max())
)

c.metric(
    "Learners with 2+ Unique Courses",
    int((unique_course_counts > 1).sum())
)

top_learners = (
    enrollment_counts
    .sort_values(ascending=False)
    .head(10)
    .reset_index(name="Enrollments")
)

fig = px.bar(
    top_learners,
    x="UserID",
    y="Enrollments",
    text="Enrollments",
    title="Top 10 Learners by Enrollment Records"
)

fig.update_layout(
    template="plotly_dark",
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)"
)

st.plotly_chart(
    fig,
    use_container_width=True
)

# ==========================================================
# COURSE LEVEL BY AGE
# ==========================================================

st.header("🎓 Course Level Preference by Age")

age_level = pd.crosstab(
    df["AgeGroup"],
    df["CourseLevel"]
).reset_index()

levels = [
    col for col in age_level.columns
    if col != "AgeGroup"
]

fig = px.bar(
    age_level,
    x="AgeGroup",
    y=levels,
    barmode="group",
    title="Age Group vs Course Level"
)

fig.update_layout(
    template="plotly_dark",
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)"
)

st.plotly_chart(
    fig,
    use_container_width=True
)

# ==========================================================
# ENROLLMENT TREND
# ==========================================================

st.header("🗓 Enrollment Trend Analysis")

if (
    "TransactionDate" in df.columns
    and df["TransactionDate"].notna().any()
):

    monthly_df = df.dropna(
        subset=["TransactionDate"]
    ).copy()

    monthly_df["Month"] = (
        monthly_df["TransactionDate"]
        .dt.to_period("M")
        .dt.to_timestamp()
    )

    monthly = (
        monthly_df.groupby("Month")
        .size()
        .reset_index(name="Enrollments")
    )

    fig = px.line(
        monthly,
        x="Month",
        y="Enrollments",
        markers=True,
        title="Monthly Enrollment Trend"
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

else:

    st.info(
        "Monthly enrollment trend is unavailable "
        "because valid transaction dates are missing."
    )

# ==========================================================
# ENROLLMENT FREQUENCY
# ==========================================================

st.header("📌 Learner Enrollment Frequency")

frequency = (
    enrollment_counts
    .value_counts()
    .sort_index()
    .reset_index()
)

frequency.columns = [
    "Enrollments per Learner",
    "Number of Learners"
]

fig = px.bar(
    frequency,
    x="Enrollments per Learner",
    y="Number of Learners",
    title="Learner Enrollment Frequency"
)

fig.update_layout(
    template="plotly_dark",
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)"
)

st.plotly_chart(
    fig,
    use_container_width=True
)

# ==========================================================
# COURSE ENROLLMENT DETAIL
# ==========================================================

st.header("📋 Course Enrollment Details")

summary = (
    df.groupby(
        [
            "CourseName",
            "CourseCategory",
            "CourseLevel",
            "CourseType"
        ]
    )
    .size()
    .reset_index(name="Enrollments")
    .sort_values(
        "Enrollments",
        ascending=False
    )
)

st.dataframe(
    summary,
    use_container_width=True,
    hide_index=True
)

st.download_button(
    "⬇ Download Course Summary CSV",
    summary.to_csv(index=False).encode("utf-8"),
    file_name="edupro_course_summary.csv",
    mime="text/csv"
)

# ==========================================================
# DATA QUALITY CHECKS
# ==========================================================

st.header("🧹 Data Quality Checks")

st.write(
    "These checks help identify missing values, duplicate "
    "records, and potential inconsistencies in the dataset."
)

with st.expander(
    "View Data Quality Results",
    expanded=False
):

    try:

        users_raw = pd.read_excel(
            "EduPro Online Platform.xlsx",
            sheet_name="Users"
        )

        courses_raw = pd.read_excel(
            "EduPro Online Platform.xlsx",
            sheet_name="Courses"
        )

        transactions_raw = pd.read_excel(
            "EduPro Online Platform.xlsx",
            sheet_name="Transactions"
        )

        user_missing = int(
            users_raw.isna().sum().sum()
        )

        course_missing = int(
            courses_raw.isna().sum().sum()
        )

        transaction_missing = int(
            transactions_raw.isna().sum().sum()
        )

        exact_duplicates = int(
            transactions_raw.duplicated().sum()
        )

        missing_user_ids = int(
            transactions_raw["UserID"].isna().sum()
        )

        missing_course_ids = int(
            transactions_raw["CourseID"].isna().sum()
        )

        unknown_users = int(
            (
                ~transactions_raw["UserID"].isin(
                    users_raw["UserID"]
                )
                &
                transactions_raw["UserID"].notna()
            ).sum()
        )

        unknown_courses = int(
            (
                ~transactions_raw["CourseID"].isin(
                    courses_raw["CourseID"]
                )
                &
                transactions_raw["CourseID"].notna()
            ).sum()
        )

        q1, q2, q3, q4 = st.columns(4)

        q1.metric(
            "Missing Values — Users",
            f"{user_missing:,}"
        )

        q2.metric(
            "Missing Values — Courses",
            f"{course_missing:,}"
        )

        q3.metric(
            "Missing Values — Transactions",
            f"{transaction_missing:,}"
        )

        q4.metric(
            "Duplicate Transaction Rows",
            f"{exact_duplicates:,}"
        )

        integrity = pd.DataFrame({

            "Check": [
                "Enrollment missing UserID",
                "Enrollment missing CourseID",
                "UserID not found in Users sheet",
                "CourseID not found in Courses sheet"
            ],

            "Records Flagged": [
                missing_user_ids,
                missing_course_ids,
                unknown_users,
                unknown_courses
            ]

        })

        st.subheader(
            "Enrollment Consistency"
        )

        st.dataframe(
            integrity,
            use_container_width=True,
            hide_index=True
        )

        if "Age" in users_raw.columns:

            ages_numeric = pd.to_numeric(
                users_raw["Age"],
                errors="coerce"
            )

            invalid_age = int(
                (
                    (ages_numeric < 0)
                    |
                    (ages_numeric > 100)
                ).sum()
            )

            st.metric(
                "Age Values Outside 0–100",
                f"{invalid_age:,}"
            )

        if {
            "UserID",
            "CourseID"
        }.issubset(transactions_raw.columns):

            repeated_pairs = int(
                transactions_raw.duplicated(
                    subset=["UserID", "CourseID"],
                    keep=False
                ).sum()
            )

            st.metric(
                "Rows in Repeated Learner-Course Pairs",
                f"{repeated_pairs:,}"
            )

            st.caption(
                "Repeated learner-course pairs are flagged for "
                "review, not automatically treated as errors."
            )

        st.caption(
            "A non-zero count is a prompt to investigate "
            "the source data. It does not by itself prove "
            "that a record is wrong."
        )

    except Exception as e:

        st.warning(
            f"Data quality checks could not be completed: {e}"
        )

# ==========================================================
# KEY INSIGHTS
# ==========================================================

st.header("💡 Key Insights")

age_top = df["AgeGroup"].value_counts().idxmax()

category_top = (
    df["CourseCategory"].value_counts().idxmax()
)

level_top = (
    df["CourseLevel"].value_counts().idxmax()
)

type_top = (
    df["CourseType"].value_counts().idxmax()
)

st.markdown(f"""
- **Highest enrollment age group:** {age_top}
- **Most popular course category:** {category_top}
- **Most popular course level:** {level_top}
- **Most enrolled course type:** {type_top}
- **Unique learners in current filter:** {learners:,}
""")

# ==========================================================
# RECOMMENDATIONS
# ==========================================================

st.header("🎯 Recommendations")

st.markdown(f"""
1. Review course availability and content for **{category_top}**,
   the leading category in the selected data.

2. Make learning pathways clear around **{level_top}** courses
   and routes to other levels.

3. Compare **{type_top}** enrollments with revenue and completion
   data before making pricing decisions.

4. Use age and category patterns to investigate learner interests,
   without assuming age causes preferences.

5. Track enrollment trends over time where valid dates are available.
""")

st.info(
    "EduPro is a descriptive analytics project. "
    "These charts identify patterns; they do not predict "
    "outcomes or prove causes."
)

# ==========================================================
# CONCLUSION
# ==========================================================

st.header("🏁 Conclusion")

st.markdown("""
EduPro combines learner, course, and transaction data to
understand learner demographics, course preferences,
and enrollment behaviour.

The dashboard presents descriptive insights through
interactive visualizations, filters, and data quality checks,
supporting more informed educational platform decisions.
""")

# ==========================================================
# FOOTER
# ==========================================================

st.markdown("---")

st.caption(
    "EduPro — Learner Analysis & Course Insights | "
    "Python • Pandas • Plotly • Streamlit"
)
