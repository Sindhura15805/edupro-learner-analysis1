import streamlit as st
import pandas as pd
import plotly.express as px

# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="EduPro | Learner Analytics",
    page_icon="🎓",
    layout="wide"
)

# ---------------- MIDNIGHT AURORA THEME ----------------

st.markdown("""
<style>
.stApp {
    background:
        radial-gradient(circle at 85% 8%, rgba(93,76,180,.22), transparent 28%),
        radial-gradient(circle at 10% 85%, rgba(45,190,174,.12), transparent 30%),
        #101426;
    color: #F2F4FF;
}
.block-container {
    max-width: 1500px;
    padding-top: 1.5rem;
}
[data-testid="stSidebar"] {
    background: #171B35;
    border-right: 1px solid #2B3152;
}
[data-testid="stMetric"] {
    background: linear-gradient(145deg, #202641, #1A2038);
    border: 1px solid #303958;
    padding: 18px;
    border-radius: 16px;
}
[data-testid="stMetricLabel"] { color: #A6AEC8; }
[data-testid="stMetricValue"] { color: #F2F4FF; }
h1, h2, h3 { color: #F2F4FF; }
.hero {
    background: linear-gradient(115deg, #202641, #26315A 55%, #174B55);
    padding: 26px 30px;
    border-radius: 20px;
    border: 1px solid #3A4568;
    margin-bottom: 22px;
}
.hero h1 { color: #F7F8FF; font-size: 2.1rem; margin: 0; }
.hero p { color: #BFC8E3; margin: 8px 0 0; }
.section-note { color: #A6AEC8; margin-bottom: 18px; }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
<h1>🎓 EduPro | Learner Analysis & Course Insights</h1>
<p>Explore learner demographics, course preferences, enrollment patterns and personalized learning suggestions.</p>
</div>
""", unsafe_allow_html=True)

# ---------------- DATA LOADING ----------------

@st.cache_data
def load_data():
    file = "EduPro Online Platform.xlsx"

    users = pd.read_excel(file, sheet_name="Users")
    courses = pd.read_excel(file, sheet_name="Courses")
    transactions = pd.read_excel(file, sheet_name="Transactions")

    df = transactions.merge(users, on="UserID", how="left")
    df = df.merge(courses, on="CourseID", how="left")

    # Support alternative category column name
    if "CourseCategory" not in df.columns and "Category" in df.columns:
        df["CourseCategory"] = df["Category"]

    if "CourseCategory" not in courses.columns and "Category" in courses.columns:
        courses["CourseCategory"] = courses["Category"]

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

    df["AgeGroup"] = df["Age"].apply(age_group)

    if "TransactionDate" in df.columns:
        df["TransactionDate"] = pd.to_datetime(
            df["TransactionDate"], errors="coerce"
        )

    return users, courses, transactions, df

try:
    users, courses, transactions, data = load_data()
except Exception as e:
    st.error(f"Workbook loading failed: {e}")
    st.info("Keep EduPro Online Platform.xlsx beside app.py.")
    st.stop()

# ---------------- DASHBOARD MENU ----------------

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

st.sidebar.markdown("## ✦ EduPro Analytics")
st.sidebar.caption("MIDNIGHT AURORA • LEARNER INSIGHTS")

dashboard = st.sidebar.selectbox("Choose Dashboard", dashboards)

# ---------------- SIDEBAR FILTERS ----------------

st.sidebar.markdown("---")
st.sidebar.subheader("Dashboard Filters")

filter_columns = {
    "Age Group": "AgeGroup",
    "Gender": "Gender",
    "Course Category": "CourseCategory",
    "Course Level": "CourseLevel",
    "Course Type": "CourseType"
}

filters = {}

for label, column in filter_columns.items():
    options = sorted(data[column].dropna().unique())
    filters[column] = st.sidebar.multiselect(
        label, options, default=options
    )

# ---------------- FILTER DATA ----------------

filtered = data.copy()

for column, selected in filters.items():
    filtered = filtered[filtered[column].isin(selected)]

if filtered.empty:
    st.warning("No records match these filters. Select more values.")
    st.stop()

st.caption(
    f"{dashboard.split('·')[-1].strip()} | "
    f"{len(filtered):,} enrollment records after filters"
)

# ---------------- CHART FUNCTION ----------------

def chart(fig, height=390):
    fig.update_layout(
        template="plotly_dark",
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=20, r=20, t=55, b=20),
        title_font=dict(size=17, color="#F2F4FF"),
        font=dict(color="#D7DDF0"),
        legend_title_text=""
    )
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="rgba(166,174,200,.12)")
    st.plotly_chart(fig, use_container_width=True)

def summary_table(df):
    st.dataframe(df, use_container_width=True, hide_index=True)

def group_summary(column):
    return filtered.groupby(column).agg(
        Enrollments=("CourseID", "count"),
        Learners=("UserID", "nunique"),
        Courses=("CourseID", "nunique")
    ).reset_index()

# ==================================================
# 1. PLATFORM OVERVIEW
# ==================================================

if dashboard.startswith("01"):
    st.subheader("Platform Overview")

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Enrollments", f"{len(filtered):,}")
    k2.metric("Unique Learners", f"{filtered.UserID.nunique():,}")
    k3.metric("Unique Courses", f"{filtered.CourseID.nunique():,}")
    k4.metric("Course Categories", f"{filtered.CourseCategory.nunique():,}")

    a, b = st.columns(2)

    cats = filtered.CourseCategory.value_counts().reset_index()
    cats.columns = ["Category", "Enrollments"]

    ages = filtered.AgeGroup.value_counts().reset_index()
    ages.columns = ["Age Group", "Enrollments"]

    with a:
        chart(px.bar(cats, x="Category", y="Enrollments",
                     title="Enrollment by Category"))

    with b:
        chart(px.pie(ages, names="Age Group", values="Enrollments",
                     hole=.48, title="Enrollment Mix by Age"))

    st.info(
        f"Average unique courses per learner: "
        f"{filtered.groupby('UserID').CourseID.nunique().mean():.2f}"
    )

# ==================================================
# 2. LEARNER DEMOGRAPHICS
# ==================================================

elif dashboard.startswith("02"):
    st.subheader("Learner Demographics")
    a, b = st.columns(2)

    age = filtered.groupby("AgeGroup").UserID.nunique().reset_index(
        name="Learners"
    )
    gender = filtered.groupby("Gender").UserID.nunique().reset_index(
        name="Learners"
    )

    with a:
        chart(px.bar(age, x="AgeGroup", y="Learners",
                     title="Unique Learners by Age Group"))

    with b:
        chart(px.pie(gender, names="Gender", values="Learners",
                     hole=.45, title="Learner Distribution by Gender"))

    summary_table(
        filtered.groupby(["AgeGroup", "Gender"]).UserID.nunique()
        .reset_index(name="Unique Learners")
    )

# ==================================================
# 3. LEARNER SEGMENTATION
# ==================================================

elif dashboard.startswith("03"):
    st.subheader("Learner Segmentation")

    per = filtered.groupby("UserID").CourseID.nunique().reset_index(
        name="Unique Courses"
    )
    per["Segment"] = per["Unique Courses"].apply(
        lambda n: "Single-course learner" if n == 1
        else "Multi-course learner"
    )

    seg = per.Segment.value_counts().reset_index()
    seg.columns = ["Segment", "Learners"]

    a, b = st.columns(2)

    with a:
        chart(px.pie(seg, names="Segment", values="Learners",
                     hole=.45, title="Single vs Multi-course Learners"))

    dist = per["Unique Courses"].value_counts().sort_index().reset_index()
    dist.columns = ["Unique Courses", "Learners"]

    with b:
        chart(px.bar(dist, x="Unique Courses", y="Learners",
                     title="Learners by Number of Courses"))

    x, y, z = st.columns(3)
    x.metric("Single-course", int((per["Unique Courses"] == 1).sum()))
    y.metric("Multi-course", int((per["Unique Courses"] > 1).sum()))
    z.metric("Average Unique Courses", f"{per['Unique Courses'].mean():.2f}")

# ==================================================
# 4. COURSE CATEGORY INSIGHTS
# ==================================================

elif dashboard.startswith("04"):
    st.subheader("Course Category Insights")
    cat = group_summary("CourseCategory").sort_values(
        "Enrollments", ascending=False
    )

    a, b = st.columns(2)

    with a:
        chart(px.bar(cat, x="CourseCategory", y="Enrollments",
                     title="Category Enrollment Ranking"))

    with b:
        chart(px.treemap(cat, path=["CourseCategory"],
                         values="Enrollments",
                         title="Enrollment Share by Category"))

    summary_table(cat)

# ==================================================
# 5. COURSE LEVEL ANALYSIS
# ==================================================

elif dashboard.startswith("05"):
    st.subheader("Course Level Analysis")
    lev = group_summary("CourseLevel")

    a, b = st.columns(2)

    with a:
        chart(px.bar(lev, x="CourseLevel", y="Enrollments",
                     title="Enrollment by Course Level"))

    with b:
        chart(px.pie(lev, names="CourseLevel", values="Enrollments",
                     hole=.45, title="Course Level Share"))

    summary_table(lev)

# ==================================================
# 6. TOP COURSE RANKINGS
# ==================================================

elif dashboard.startswith("06"):
    st.subheader("Top Course Rankings")
    name = "CourseName" if "CourseName" in filtered.columns else "CourseID"

    top = filtered.groupby(name).agg(
        Enrollments=("UserID", "count"),
        Learners=("UserID", "nunique")
    ).reset_index().sort_values(
        "Enrollments", ascending=False
    ).head(10).rename(columns={name: "Course"})

    chart(px.bar(top.sort_values("Enrollments"),
                 x="Enrollments", y="Course",
                 orientation="h", title="Top 10 Courses by Enrollment"))

    summary_table(top)

# ==================================================
# 7. LEARNER PREFERENCE ANALYTICS
# ==================================================

elif dashboard.startswith("07"):
    st.subheader("Learner Preference Analytics")
    a, b = st.columns(2)

    with a:
        chart(px.imshow(
            pd.crosstab(filtered.AgeGroup, filtered.CourseCategory),
            text_auto=True, aspect="auto",
            title="Age Group vs Course Category"
        ))

    with b:
        chart(px.imshow(
            pd.crosstab(filtered.Gender, filtered.CourseLevel),
            text_auto=True, aspect="auto",
            title="Gender vs Course Level"
        ))

    st.caption("Heatmap values represent enrollment records, not unique learners.")

# ==================================================
# 8. ENROLLMENT TREND ANALYSIS
# ==================================================

elif dashboard.startswith("08"):
    st.subheader("Enrollment Trend Analysis")

    if "TransactionDate" not in filtered.columns or \
            filtered.TransactionDate.notna().sum() == 0:
        st.warning("TransactionDate is missing or has no valid dates.")
    else:
        dated = filtered.dropna(subset=["TransactionDate"]).copy()
        dated["Month"] = dated.TransactionDate.dt.to_period("M").astype(str)

        monthly = dated.groupby("Month").size().reset_index(
            name="Enrollments"
        )

        chart(px.line(monthly, x="Month", y="Enrollments",
                      markers=True, title="Monthly Enrollment Trend"))

        summary_table(monthly)

# ==================================================
# 9. COURSE TYPE INSIGHTS
# ==================================================

elif dashboard.startswith("09"):
    st.subheader("Course Type Insights")
    typ = group_summary("CourseType").sort_values(
        "Enrollments", ascending=False
    )

    a, b = st.columns(2)

    with a:
        chart(px.bar(typ, x="CourseType", y="Enrollments",
                     title="Enrollment by Course Type"))

    with b:
        chart(px.pie(typ, names="CourseType", values="Enrollments",
                     hole=.45, title="Course Type Share"))

    summary_table(typ)

# ==================================================
# 10. PERSONALIZED COURSE RECOMMENDATION
# ==================================================

else:
    st.subheader("Personalized Course Recommendation")
    st.markdown(
        '<p class="section-note">Select a learner to suggest new courses '
        'that match their previous category preferences.</p>',
        unsafe_allow_html=True
    )

    ids = sorted(filtered.UserID.dropna().unique())
    learner = st.selectbox("Select Learner ID", ids)

    history = filtered[filtered.UserID == learner]
    enrolled = history.CourseID.dropna().unique()
    preferences = history.CourseCategory.dropna().value_counts()

    a, b, c = st.columns(3)
    a.metric("Learner ID", str(learner))
    b.metric("Previously Enrolled Courses", len(enrolled))
    c.metric("Preferred Categories", len(preferences))

    cols = [x for x in ["CourseName", "CourseCategory",
                        "CourseLevel", "CourseType"] if x in history.columns]

    st.markdown("#### Learner's Course History")
    summary_table(history[cols].drop_duplicates())

    pool = courses.copy()

    if "CourseCategory" not in pool.columns and "Category" in pool.columns:
        pool["CourseCategory"] = pool["Category"]

    rec = pool[
        pool.CourseCategory.isin(preferences.index)
        & ~pool.CourseID.isin(enrolled)
    ].copy()

    if rec.empty:
        st.info("No new courses are available in the learner's preferred categories.")
    else:
        rec["Preference Match"] = rec.CourseCategory.map(preferences)
        rec = rec.sort_values("Preference Match", ascending=False)

        cols = [x for x in ["CourseName", "CourseCategory", "CourseLevel",
                            "CourseType", "Preference Match"] if x in rec.columns]

        st.markdown("#### Recommended Courses")
        summary_table(rec[cols].drop_duplicates())

        st.caption(
            "Rule-based suggestions use past category choices "
            "and exclude courses already enrolled in."
        )

# ---------------- CSV EXPORT ----------------

st.markdown("---")
st.subheader("Download Filtered Enrollment Data")

st.download_button(
    "⬇ Download CSV",
    filtered.to_csv(index=False).encode("utf-8"),
    "EduPro_Filtered_Enrollments.csv",
    "text/csv"
)

st.caption("EduPro Learner Analytics • Python • Pandas • Streamlit • Plotly")
