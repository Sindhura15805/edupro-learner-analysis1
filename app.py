import streamlit as st
import pandas as pd
import plotly.express as px

# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="EduPro | Learner Analytics",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================
# MIDNIGHT AURORA THEME
# ============================================================

st.markdown("""
<style>
:root {
    --bg: #101426;
    --panel: #1A2038;
    --panel2: #202641;
    --border: #303958;
    --text: #F2F4FF;
    --muted: #A6AEC8;
    --teal: #45E0C1;
    --lavender: #A99BFF;
}

.stApp {
    background:
      radial-gradient(circle at 88% 4%, rgba(169,155,255,.17), transparent 26%),
      radial-gradient(circle at 8% 88%, rgba(69,224,193,.10), transparent 28%),
      var(--bg);
    color: var(--text);
}

.block-container {
    max-width: 1500px;
    padding-top: 1.35rem;
}

[data-testid="stSidebar"] {
    background: #171B35;
    border-right: 1px solid #2B3152;
}

[data-testid="stMetric"] {
    background: linear-gradient(145deg, #202641, #1A2038);
    border: 1px solid #303958;
    border-radius: 16px;
    padding: 18px 20px;
}

[data-testid="stMetricLabel"] {
    color: #A6AEC8;
}

[data-testid="stMetricValue"] {
    color: #F2F4FF;
}

h1, h2, h3 {
    color: #F2F4FF;
}

.hero {
    background: linear-gradient(115deg, #202641, #26315A 58%, #174B55);
    border: 1px solid #3A4568;
    border-radius: 22px;
    padding: 27px 31px;
    margin-bottom: 22px;
    box-shadow: 0 12px 35px rgba(0,0,0,.15);
}

.hero h1 {
    margin: 0;
    font-size: 2.05rem;
    color: #F7F8FF;
}

.hero p {
    color: #BFC8E3;
    margin: 8px 0 0;
    font-size: 1rem;
}

.eyebrow {
    color: #45E0C1;
    letter-spacing: 2px;
    font-size: .72rem;
    font-weight: 700;
}

.section-note {
    color: #A6AEC8;
    margin: -6px 0 18px;
}

div[data-testid="stPlotlyChart"] {
    background: rgba(26,32,56,.45);
    border: 1px solid rgba(48,57,88,.55);
    border-radius: 16px;
    padding: 7px;
}

.stButton button,
.stDownloadButton button {
    border-radius: 10px;
}
</style>
""", unsafe_allow_html=True)

# ============================================================
# HEADER
# ============================================================

st.markdown("""
<div class="hero">
    <div class="eyebrow">
        LEARNER INTELLIGENCE • COURSE INSIGHTS
    </div>

    <h1>🎓 EduPro Analytics</h1>

    <p>
        Understand your learners, explore course performance,
        and discover learning preferences.
    </p>
</div>
""", unsafe_allow_html=True)

# ============================================================
# LOAD EXCEL DATA
# ============================================================

@st.cache_data
def load_data():

    workbook = "EduPro Online Platform.xlsx"

    users = pd.read_excel(
        workbook,
        sheet_name="Users"
    )

    courses = pd.read_excel(
        workbook,
        sheet_name="Courses"
    )

    transactions = pd.read_excel(
        workbook,
        sheet_name="Transactions"
    )

    # Merge transaction data with learner data
    data = transactions.merge(
        users,
        on="UserID",
        how="left"
    )

    # Merge with course information
    data = data.merge(
        courses,
        on="CourseID",
        how="left"
    )

    # Handle alternate category column name
    if "CourseCategory" not in data.columns and "Category" in data.columns:
        data["CourseCategory"] = data["Category"]

    if "CourseCategory" not in courses.columns and "Category" in courses.columns:
        courses["CourseCategory"] = courses["Category"]

    # Create age groups
    def age_group(age):

        if pd.isna(age):
            return "Unknown"

        if age < 18:
            return "Below 18"

        if age <= 25:
            return "18-25"

        if age <= 35:
            return "26-35"

        if age <= 45:
            return "36-45"

        return "Above 45"

    if "Age" in data.columns:
        data["AgeGroup"] = data["Age"].apply(age_group)

    else:
        data["AgeGroup"] = "Unknown"

    # Convert transaction date
    if "TransactionDate" in data.columns:

        data["TransactionDate"] = pd.to_datetime(
            data["TransactionDate"],
            errors="coerce"
        )

    # Handle missing expected columns
    for col in [
        "Gender",
        "CourseCategory",
        "CourseLevel",
        "CourseType"
    ]:

        if col not in data.columns:
            data[col] = "Unknown"

    for col in ["UserID", "CourseID"]:

        if col not in data.columns:
            data[col] = pd.NA

    return users, courses, transactions, data


try:

    users, courses, transactions, data = load_data()

except Exception as error:

    st.error(f"Could not load the Excel workbook: {error}")

    st.info(
        "Place 'EduPro Online Platform.xlsx' "
        "in the same folder as app.py."
    )

    st.stop()

# ============================================================
# DASHBOARD MENU
# ============================================================

dashboards = [
    "01 · Platform Overview",
    "02 · Learner Demographics",
    "03 · Learner Segmentation",
    "04 · Course Category Insights",
    "05 · Course Level Analysis",
    "06 · Top Course Rankings",
    "07 · Learner Preference Analytics",
    "08 · Enrollment Trend Analysis",
    "09 · Course Type Insights",
    "10 · Personalized Course Recommendation"
]

st.sidebar.markdown("## ✦ EduPro")

st.sidebar.caption(
    "MIDNIGHT AURORA • ANALYTICS"
)

dashboard = st.sidebar.selectbox(
    "Explore dashboard",
    dashboards
)

# ============================================================
# SIDEBAR FILTERS
# ============================================================

st.sidebar.markdown("---")

st.sidebar.markdown(
    "### Refine your view"
)

filter_fields = {

    "Age group": "AgeGroup",

    "Gender": "Gender",

    "Category": "CourseCategory",

    "Course level": "CourseLevel",

    "Course type": "CourseType"

}

selected_filters = {}

for label, field in filter_fields.items():

    values = sorted(
        data[field].dropna().unique(),
        key=str
    )

    selected_filters[field] = st.sidebar.multiselect(
        label,
        values,
        default=values
    )

# Apply filters
filtered = data.copy()

for field, values in selected_filters.items():

    filtered = filtered[
        filtered[field].isin(values)
    ]

# Check filtered data
if filtered.empty:

    st.warning(
        "No data matches the selected filters. "
        "Try selecting more values."
    )

    st.stop()

st.caption(
    f"Viewing **{dashboard.split('·')[-1].strip()}**  ·  "
    f"{len(filtered):,} enrollment records"
)

# ============================================================
# CHART STYLING FUNCTION
# ============================================================

def chart(fig, height=390):

    fig.update_layout(

        template="plotly_dark",

        height=height,

        paper_bgcolor="rgba(0,0,0,0)",

        plot_bgcolor="rgba(0,0,0,0)",

        margin=dict(
            l=20,
            r=20,
            t=55,
            b=20
        ),

        title_font=dict(
            size=17,
            color="#F2F4FF"
        ),

        font=dict(
            color="#D7DDF0"
        ),

        legend_title_text=""

    )

    fig.update_xaxes(
        showgrid=False
    )

    fig.update_yaxes(
        gridcolor="rgba(166,174,200,.12)"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

# ============================================================
# TABLE FUNCTION
# ============================================================

def table(frame):

    st.dataframe(
        frame,
        use_container_width=True,
        hide_index=True
    )

# ============================================================
# GROUPED ANALYTICS FUNCTION
# ============================================================

def grouped(field):

    return filtered.groupby(field).agg(

        Enrollments=("CourseID", "count"),

        Learners=("UserID", "nunique"),

        Courses=("CourseID", "nunique")

    ).reset_index()

# ============================================================
# DASHBOARD 1: PLATFORM OVERVIEW
# ============================================================

if dashboard.startswith("01"):

    st.subheader(
        "Platform Overview"
    )

    k1, k2, k3, k4 = st.columns(4)

    k1.metric(
        "Total Enrollments",
        f"{len(filtered):,}"
    )

    k2.metric(
        "Unique Learners",
        f"{filtered.UserID.nunique():,}"
    )

    k3.metric(
        "Unique Courses",
        f"{filtered.CourseID.nunique():,}"
    )

    k4.metric(
        "Course Categories",
        f"{filtered.CourseCategory.nunique():,}"
    )

    categories = (
        filtered.CourseCategory.value_counts()
        .reset_index()
    )

    categories.columns = [
        "Category",
        "Enrollments"
    ]

    ages = (
        filtered.AgeGroup.value_counts()
        .reset_index()
    )

    ages.columns = [
        "Age Group",
        "Enrollments"
    ]

    left, right = st.columns(2)

    with left:

        chart(
            px.bar(
                categories,
                x="Category",
                y="Enrollments",
                title="Enrollments by Course Category"
            )
        )

    with right:

        chart(
            px.pie(
                ages,
                names="Age Group",
                values="Enrollments",
                hole=.48,
                title="Learner Enrollment Mix"
            )
        )

    avg = (
        filtered.groupby("UserID")
        .CourseID.nunique()
        .mean()
    )

    st.info(
        f"Average unique courses per learner: **{avg:.2f}**"
    )

# ============================================================
# DASHBOARD 2: LEARNER DEMOGRAPHICS
# ============================================================

elif dashboard.startswith("02"):

    st.subheader(
        "Learner Demographics"
    )

    left, right = st.columns(2)

    age = (
        filtered.groupby("AgeGroup")
        .UserID.nunique()
        .reset_index(name="Learners")
    )

    gender = (
        filtered.groupby("Gender")
        .UserID.nunique()
        .reset_index(name="Learners")
    )

    with left:

        chart(
            px.bar(
                age,
                x="AgeGroup",
                y="Learners",
                title="Learners by Age Group"
            )
        )

    with right:

        chart(
            px.pie(
                gender,
                names="Gender",
                values="Learners",
                hole=.45,
                title="Learner Distribution by Gender"
            )
        )

    table(
        filtered.groupby(
            ["AgeGroup", "Gender"]
        ).UserID.nunique().reset_index(
            name="Unique Learners"
        )
    )

# ============================================================
# DASHBOARD 3: LEARNER SEGMENTATION
# ============================================================

elif dashboard.startswith("03"):

    st.subheader(
        "Learner Segmentation"
    )

    per_user = (
        filtered.groupby("UserID")
        .CourseID.nunique()
        .reset_index(name="Unique Courses")
    )

    per_user["Segment"] = per_user["Unique Courses"].map(

        lambda n:
        "Single-course learner"
        if n == 1
        else "Multi-course learner"

    )

    segments = (
        per_user.Segment.value_counts()
        .reset_index()
    )

    segments.columns = [
        "Segment",
        "Learners"
    ]

    distribution = (
        per_user["Unique Courses"]
        .value_counts()
        .sort_index()
        .reset_index()
    )

    distribution.columns = [
        "Unique Courses",
        "Learners"
    ]

    left, right = st.columns(2)

    with left:

        chart(
            px.pie(
                segments,
                names="Segment",
                values="Learners",
                hole=.45,
                title="Single vs Multi-course Learners"
            )
        )

    with right:

        chart(
            px.bar(
                distribution,
                x="Unique Courses",
                y="Learners",
                title="Learners by Course Count"
            )
        )

    a, b, c = st.columns(3)

    a.metric(
        "Single-course learners",
        int(
            (per_user["Unique Courses"] == 1).sum()
        )
    )

    b.metric(
        "Multi-course learners",
        int(
            (per_user["Unique Courses"] > 1).sum()
        )
    )

    c.metric(
        "Average courses",
        f"{per_user['Unique Courses'].mean():.2f}"
    )

# ============================================================
# DASHBOARD 4: COURSE CATEGORY INSIGHTS
# ============================================================

elif dashboard.startswith("04"):

    st.subheader(
        "Course Category Insights"
    )

    category_data = (
        grouped("CourseCategory")
        .sort_values(
            "Enrollments",
            ascending=False
        )
    )

    left, right = st.columns(2)

    with left:

        chart(
            px.bar(
                category_data,
                x="CourseCategory",
                y="Enrollments",
                title="Category Enrollment Ranking"
            )
        )

    with right:

        chart(
            px.treemap(
                category_data,
                path=["CourseCategory"],
                values="Enrollments",
                title="Category Enrollment Share"
            )
        )

    table(category_data)

# ============================================================
# DASHBOARD 5: COURSE LEVEL ANALYSIS
# ============================================================

elif dashboard.startswith("05"):

    st.subheader(
        "Course Level Analysis"
    )

    level_data = grouped(
        "CourseLevel"
    )

    left, right = st.columns(2)

    with left:

        chart(
            px.bar(
                level_data,
                x="CourseLevel",
                y="Enrollments",
                title="Enrollments by Course Level"
            )
        )

    with right:

        chart(
            px.pie(
                level_data,
                names="CourseLevel",
                values="Enrollments",
                hole=.45,
                title="Course Level Mix"
            )
        )

    table(level_data)

# ============================================================
# DASHBOARD 6: TOP COURSE RANKINGS
# ============================================================

elif dashboard.startswith("06"):

    st.subheader(
        "Top Course Rankings"
    )

    course_label = (
        "CourseName"
        if "CourseName" in filtered.columns
        else "CourseID"
    )

    ranking = (
        filtered.groupby(course_label)
        .agg(
            Enrollments=("UserID", "count"),
            Learners=("UserID", "nunique")
        )
        .reset_index()
        .sort_values(
            "Enrollments",
            ascending=False
        )
        .head(10)
    )

    ranking = ranking.rename(
        columns={
            course_label: "Course"
        }
    )

    chart(
        px.bar(
            ranking.sort_values("Enrollments"),
            x="Enrollments",
            y="Course",
            orientation="h",
            title="Top 10 Courses by Enrollment"
        )
    )

    table(ranking)

# ============================================================
# DASHBOARD 7: LEARNER PREFERENCE ANALYTICS
# ============================================================

elif dashboard.startswith("07"):

    st.subheader(
        "Learner Preference Analytics"
    )

    left, right = st.columns(2)

    with left:

        chart(
            px.imshow(
                pd.crosstab(
                    filtered.AgeGroup,
                    filtered.CourseCategory
                ),
                text_auto=True,
                aspect="auto",
                title="Age Group vs Course Category"
            )
        )

    with right:

        chart(
            px.imshow(
                pd.crosstab(
                    filtered.Gender,
                    filtered.CourseLevel
                ),
                text_auto=True,
                aspect="auto",
                title="Gender vs Course Level"
            )
        )

    st.caption(
        "Heatmap values represent enrollment records, "
        "not unique learners."
    )

# ============================================================
# DASHBOARD 8: ENROLLMENT TREND ANALYSIS
# ============================================================

elif dashboard.startswith("08"):

    st.subheader(
        "Enrollment Trend Analysis"
    )

    if (
        "TransactionDate" not in filtered.columns
        or filtered.TransactionDate.notna().sum() == 0
    ):

        st.warning(
            "No valid TransactionDate values "
            "were found in the workbook."
        )

    else:

        dated = filtered.dropna(
            subset=["TransactionDate"]
        ).copy()

        dated["Month"] = (
            dated.TransactionDate
            .dt.to_period("M")
            .astype(str)
        )

        monthly = (
            dated.groupby("Month")
            .size()
            .reset_index(name="Enrollments")
        )

        chart(
            px.line(
                monthly,
                x="Month",
                y="Enrollments",
                markers=True,
                title="Monthly Enrollment Trend"
            )
        )

        table(monthly)

# ============================================================
# DASHBOARD 9: COURSE TYPE INSIGHTS
# ============================================================

elif dashboard.startswith("09"):

    st.subheader(
        "Course Type Insights"
    )

    type_data = (
        grouped("CourseType")
        .sort_values(
            "Enrollments",
            ascending=False
        )
    )

    left, right = st.columns(2)

    with left:

        chart(
            px.bar(
                type_data,
                x="CourseType",
                y="Enrollments",
                title="Enrollments by Course Type"
            )
        )

    with right:

        chart(
            px.pie(
                type_data,
                names="CourseType",
                values="Enrollments",
                hole=.45,
                title="Course Type Distribution"
            )
        )

    table(type_data)

# ============================================================
# DASHBOARD 10: PERSONALIZED COURSE RECOMMENDATION
# ============================================================

else:

    st.subheader(
        "Personalized Course Recommendation"
    )

    st.markdown(
        '<p class="section-note">'
        'Discover new courses based on a learner’s '
        'previous category choices.'
        '</p>',
        unsafe_allow_html=True
    )

    learner_ids = sorted(
        filtered.UserID.dropna().unique(),
        key=str
    )

    if not learner_ids:

        st.warning(
            "No learner IDs are available "
            "in the filtered data."
        )

    else:

        learner = st.selectbox(
            "Select Learner ID",
            learner_ids
        )

        history = filtered[
            filtered.UserID == learner
        ]

        enrolled = (
            history.CourseID.dropna()
            .unique()
        )

        preferences = (
            history.CourseCategory.dropna()
            .value_counts()
        )

        a, b, c = st.columns(3)

        a.metric(
            "Learner ID",
            str(learner)
        )

        b.metric(
            "Courses Enrolled",
            len(enrolled)
        )

        c.metric(
            "Preferred Categories",
            len(preferences)
        )

        history_cols = [
            c for c in [
                "CourseName",
                "CourseCategory",
                "CourseLevel",
                "CourseType"
            ]
            if c in history.columns
        ]

        st.markdown(
            "#### Learning History"
        )

        table(
            history[history_cols]
            .drop_duplicates()
        )

        pool = courses.copy()

        if (
            "CourseCategory" not in pool.columns
            and "Category" in pool.columns
        ):

            pool["CourseCategory"] = pool["Category"]

        if (
            "CourseCategory" not in pool.columns
            or "CourseID" not in pool.columns
        ):

            st.warning(
                "Course catalog needs CourseID "
                "and CourseCategory columns."
            )

        else:

            recommendations = pool[

                pool.CourseCategory.isin(
                    preferences.index
                )

                &

                ~pool.CourseID.isin(
                    enrolled
                )

            ].copy()

            if recommendations.empty:

                st.info(
                    "No new courses found in the "
                    "learner’s preferred categories."
                )

            else:

                recommendations["Preference Match"] = (
                    recommendations.CourseCategory.map(
                        preferences
                    )
                )

                recommendations = (
                    recommendations.sort_values(
                        "Preference Match",
                        ascending=False
                    )
                )

                rec_cols = [
                    c for c in [
                        "CourseName",
                        "CourseCategory",
                        "CourseLevel",
                        "CourseType",
                        "Preference Match"
                    ]
                    if c in recommendations.columns
                ]

                st.markdown(
                    "#### Recommended Courses"
                )

                table(
                    recommendations[rec_cols]
                    .drop_duplicates()
                )

                st.caption(
                    "Rule-based recommendations use past "
                    "category preferences and exclude "
                    "courses already enrolled in."
                )

# ============================================================
# CSV EXPORT
# ============================================================

st.markdown("---")

st.subheader(
    "Export Your Filtered Data"
)

st.download_button(

    "⬇ Download Enrollment Data (CSV)",

    filtered.to_csv(
        index=False
    ).encode("utf-8"),

    "EduPro_Filtered_Enrollments.csv",

    "text/csv"

)

# ============================================================
# FOOTER
# ============================================================

st.caption(
    "EduPro Learner Analytics  •  Python  •  "
    "Pandas  •  Streamlit  •  Plotly"
)
