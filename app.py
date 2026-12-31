import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="EduPro | Learner Analytics",
    page_icon="🎓",
    layout="wide"
)

# ---------------- MIDNIGHT AURORA THEME ----------------

st.markdown("""
<style>
.stApp {
 background: radial-gradient(circle at 85% 8%,rgba(93,76,180,.22),transparent 28%),
 radial-gradient(circle at 10% 85%,rgba(45,190,174,.12),transparent 30%),#101426;
 color:#F2F4FF;
}
.block-container{max-width:1500px;padding-top:1.5rem}
[data-testid="stSidebar"]{background:#171B35;border-right:1px solid #2B3152}
[data-testid="stMetric"]{background:linear-gradient(145deg,#202641,#1A2038);
 border:1px solid #303958;padding:18px;border-radius:16px}
[data-testid="stMetricLabel"]{color:#A6AEC8}
[data-testid="stMetricValue"]{color:#F2F4FF}
h1,h2,h3{color:#F2F4FF}
.hero{background:linear-gradient(115deg,#202641,#26315A 55%,#174B55);
 padding:26px 30px;border-radius:20px;border:1px solid #3A4568;margin-bottom:22px}
.hero h1{margin:0;color:#F7F8FF;font-size:2.1rem}
.hero p{color:#BFC8E3;margin:8px 0 0}
.section-note{color:#A6AEC8;margin-top:-8px;margin-bottom:18px}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
<h1>🎓 EduPro | Learner Analysis & Course Insights</h1>
<p>Explore learner demographics, course preferences, enrollment patterns and business insights.</p>
</div>
""", unsafe_allow_html=True)


# ---------------- DATA LOADING ----------------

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
    ).merge(
        courses,
        on="CourseID",
        how="left"
    )

    if "CourseCategory" not in df.columns and "Category" in df.columns:
        df["CourseCategory"] = df["Category"]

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
            df["TransactionDate"],
            errors="coerce"
        )

    return users, courses, transactions, df


try:
    users, courses, transactions, data = load_data()

except Exception as e:

    st.error(
        f"Workbook load failed. Keep 'EduPro Online Platform.xlsx' "
        f"beside app.py. Details: {e}"
    )

    st.stop()


# ---------------- SIDEBAR ----------------

st.sidebar.markdown("## ✦ EduPro Analytics")
st.sidebar.caption("MIDNIGHT AURORA • LEARNER INSIGHTS")

dashboard = st.sidebar.selectbox(
    "Choose Dashboard",
    [
        "01 · Platform Overview",
        "02 · Learner Demographics",
        "03 · Learner Segmentation",
        "04 · Course Category Insights",
        "05 · Course Level Analysis",
        "06 · Top Course Rankings",
        "07 · Learner Preference Analytics",
        "08 · Enrollment Trend Analysis",
        "09 · Course Type Insights",
        "10 · Multi-Category Analysis & Business Insights"
    ]
)

st.sidebar.markdown("---")
st.sidebar.subheader("Dashboard Filters")

age_options = sorted(data["AgeGroup"].dropna().unique())
gender_options = sorted(data["Gender"].dropna().unique())
category_options = sorted(data["CourseCategory"].dropna().unique())
level_options = sorted(data["CourseLevel"].dropna().unique())
type_options = sorted(data["CourseType"].dropna().unique())

age_f = st.sidebar.multiselect(
    "Age Group",
    age_options,
    default=age_options
)

gender_f = st.sidebar.multiselect(
    "Gender",
    gender_options,
    default=gender_options
)

cat_f = st.sidebar.multiselect(
    "Course Category",
    category_options,
    default=category_options
)

level_f = st.sidebar.multiselect(
    "Course Level",
    level_options,
    default=level_options
)

type_f = st.sidebar.multiselect(
    "Course Type",
    type_options,
    default=type_options
)


# ---------------- FILTER DATA ----------------

filtered = data[
    data["AgeGroup"].isin(age_f) &
    data["Gender"].isin(gender_f) &
    data["CourseCategory"].isin(cat_f) &
    data["CourseLevel"].isin(level_f) &
    data["CourseType"].isin(type_f)
].copy()

if filtered.empty:
    st.warning("No records match these filters. Select more values.")
    st.stop()


# ---------------- CHART DESIGN ----------------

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


st.caption(
    f"{dashboard.split('·')[-1].strip()} | "
    f"{len(filtered):,} enrollment records after filters"
)


# ---------------- 1. PLATFORM OVERVIEW ----------------

if dashboard.startswith("01"):

    st.subheader("Platform Overview")

    k1, k2, k3, k4 = st.columns(4)

    k1.metric("Total Enrollments", f"{len(filtered):,}")
    k2.metric("Unique Learners", f"{filtered.UserID.nunique():,}")
    k3.metric("Unique Courses", f"{filtered.CourseID.nunique():,}")
    k4.metric("Course Categories", f"{filtered.CourseCategory.nunique():,}")

    a, b = st.columns(2)

    cats = filtered.CourseCategory.value_counts().rename_axis(
        "Category"
    ).reset_index(name="Enrollments")

    ages = filtered.AgeGroup.value_counts().rename_axis(
        "Age Group"
    ).reset_index(name="Enrollments")

    with a:
        chart(
            px.bar(
                cats,
                x="Category",
                y="Enrollments",
                title="Enrollment by Category"
            )
        )

    with b:
        chart(
            px.pie(
                ages,
                names="Age Group",
                values="Enrollments",
                hole=.48,
                title="Enrollment Mix by Age"
            )
        )

    st.info(
        f"Average unique courses per learner: "
        f"**{filtered.groupby('UserID').CourseID.nunique().mean():.2f}**"
    )


# ---------------- 2. LEARNER DEMOGRAPHICS ----------------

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
        chart(
            px.bar(
                age,
                x="AgeGroup",
                y="Learners",
                title="Unique Learners by Age Group"
            )
        )

    with b:
        chart(
            px.pie(
                gender,
                names="Gender",
                values="Learners",
                hole=.45,
                title="Learner Distribution by Gender"
            )
        )

    st.dataframe(
        filtered.groupby(
            ["AgeGroup", "Gender"]
        ).UserID.nunique().reset_index(
            name="Unique Learners"
        ),
        use_container_width=True,
        hide_index=True
    )


# ---------------- 3. LEARNER SEGMENTATION ----------------

elif dashboard.startswith("03"):

    st.subheader("Learner Segmentation")

    per = filtered.groupby("UserID").CourseID.nunique().reset_index(
        name="Unique Courses"
    )

    per["Segment"] = per["Unique Courses"].apply(
        lambda n: "Single-course learner"
        if n == 1
        else "Multi-course learner"
    )

    seg = per.Segment.value_counts().reset_index()
    seg.columns = ["Segment", "Learners"]

    a, b = st.columns(2)

    with a:
        chart(
            px.pie(
                seg,
                names="Segment",
                values="Learners",
                hole=.45,
                title="Single vs Multi-course Learners"
            )
        )

    dist = per["Unique Courses"].value_counts().sort_index().reset_index()
    dist.columns = ["Unique Courses", "Learners"]

    with b:
        chart(
            px.bar(
                dist,
                x="Unique Courses",
                y="Learners",
                title="Learners by Number of Courses"
            )
        )

    x, y, z = st.columns(3)

    x.metric("Single-course", int((per["Unique Courses"] == 1).sum()))
    y.metric("Multi-course", int((per["Unique Courses"] > 1).sum()))
    z.metric("Avg. unique courses", f"{per['Unique Courses'].mean():.2f}")


# ---------------- 4. COURSE CATEGORY INSIGHTS ----------------

elif dashboard.startswith("04"):

    st.subheader("Course Category Insights")

    cat = filtered.groupby("CourseCategory").agg(
        Enrollments=("CourseID", "count"),
        Learners=("UserID", "nunique"),
        Courses=("CourseID", "nunique")
    ).reset_index().sort_values(
        "Enrollments",
        ascending=False
    )

    a, b = st.columns(2)

    with a:
        chart(
            px.bar(
                cat,
                x="CourseCategory",
                y="Enrollments",
                title="Category Enrollment Ranking"
            )
        )

    with b:
        chart(
            px.treemap(
                cat,
                path=["CourseCategory"],
                values="Enrollments",
                title="Enrollment Share by Category"
            )
        )

    st.dataframe(
        cat,
        use_container_width=True,
        hide_index=True
    )


# ---------------- 5. COURSE LEVEL ANALYSIS ----------------

elif dashboard.startswith("05"):

    st.subheader("Course Level Analysis")

    lev = filtered.groupby("CourseLevel").agg(
        Enrollments=("CourseID", "count"),
        Learners=("UserID", "nunique"),
        Courses=("CourseID", "nunique")
    ).reset_index()

    a, b = st.columns(2)

    with a:
        chart(
            px.bar(
                lev,
                x="CourseLevel",
                y="Enrollments",
                title="Enrollment by Course Level"
            )
        )

    with b:
        chart(
            px.pie(
                lev,
                names="CourseLevel",
                values="Enrollments",
                hole=.45,
                title="Course Level Share"
            )
        )

    st.dataframe(
        lev,
        use_container_width=True,
        hide_index=True
    )


# ---------------- 6. TOP COURSE RANKINGS ----------------

elif dashboard.startswith("06"):

    st.subheader("Top Course Rankings")

    name = "CourseName" if "CourseName" in filtered.columns else "CourseID"

    top = filtered.groupby(name).agg(
        Enrollments=("UserID", "count"),
        Learners=("UserID", "nunique")
    ).reset_index().sort_values(
        "Enrollments",
        ascending=False
    ).head(10).rename(
        columns={name: "Course"}
    )

    chart(
        px.bar(
            top.sort_values("Enrollments"),
            x="Enrollments",
            y="Course",
            orientation="h",
            title="Top 10 Courses by Enrollment"
        )
    )

    st.dataframe(
        top,
        use_container_width=True,
        hide_index=True
    )


# ---------------- 7. LEARNER PREFERENCE ANALYTICS ----------------

elif dashboard.startswith("07"):

    st.subheader("Learner Preference Analytics")

    a, b = st.columns(2)

    with a:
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

    with b:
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
        "Heatmap values represent enrollment records, not unique learners."
    )


# ---------------- 8. ENROLLMENT TREND ANALYSIS ----------------

elif dashboard.startswith("08"):

    st.subheader("Enrollment Trend Analysis")

    if (
        "TransactionDate" not in filtered.columns
        or filtered.TransactionDate.notna().sum() == 0
    ):

        st.warning(
            "TransactionDate is missing or has no valid dates."
        )

    else:

        dated = filtered.dropna(
            subset=["TransactionDate"]
        ).copy()

        dated["Month"] = dated.TransactionDate.dt.to_period(
            "M"
        ).astype(str)

        monthly = dated.groupby("Month").size().reset_index(
            name="Enrollments"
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

        st.dataframe(
            monthly,
            use_container_width=True,
            hide_index=True
        )


# ---------------- 9. COURSE TYPE INSIGHTS ----------------

elif dashboard.startswith("09"):

    st.subheader("Course Type Insights")

    typ = filtered.groupby("CourseType").agg(
        Enrollments=("CourseID", "count"),
        Learners=("UserID", "nunique"),
        Courses=("CourseID", "nunique")
    ).reset_index().sort_values(
        "Enrollments",
        ascending=False
    )

    a, b = st.columns(2)

    with a:
        chart(
            px.bar(
                typ,
                x="CourseType",
                y="Enrollments",
                title="Enrollment by Course Type"
            )
        )

    with b:
        chart(
            px.pie(
                typ,
                names="CourseType",
                values="Enrollments",
                hole=.45,
                title="Course Type Share"
            )
        )

    st.dataframe(
        typ,
        use_container_width=True,
        hide_index=True
    )


# ---------------- 10. MULTI-CATEGORY ANALYSIS & BUSINESS INSIGHTS ----------------

else:

    st.subheader("Multi-Category Analysis & Business Insights")

    st.markdown(
        '<p class="section-note">'
        'Compare enrollment patterns across course categories, levels, '
        'types and learner demographics to identify useful platform insights.'
        '</p>',
        unsafe_allow_html=True
    )

    # Category and Level Comparison

    category_level = pd.crosstab(
        filtered["CourseCategory"],
        filtered["CourseLevel"]
    ).reset_index()

    st.markdown("### Course Category vs Course Level")

    chart(
        px.bar(
            filtered,
            x="CourseCategory",
            color="CourseLevel",
            title="Enrollment Across Categories and Course Levels",
            barmode="stack"
        )
    )

    st.dataframe(
        category_level,
        use_container_width=True,
        hide_index=True
    )

    # Category and Course Type Comparison

    st.markdown("### Course Category vs Course Type")

    chart(
        px.bar(
            filtered,
            x="CourseCategory",
            color="CourseType",
            title="Free and Paid Enrollment Across Categories",
            barmode="group"
        )
    )

    category_type = pd.crosstab(
        filtered["CourseCategory"],
        filtered["CourseType"]
    ).reset_index()

    st.dataframe(
        category_type,
        use_container_width=True,
        hide_index=True
    )

    # Age Group and Category Comparison

    st.markdown("### Age Group vs Course Category")

    chart(
        px.bar(
            filtered,
            x="AgeGroup",
            color="CourseCategory",
            title="Category Preferences Across Age Groups",
            barmode="stack"
        )
    )

    # Business Insights

    st.markdown("### Business Insights")

    top_category = filtered["CourseCategory"].value_counts().idxmax()
    top_level = filtered["CourseLevel"].value_counts().idxmax()
    top_type = filtered["CourseType"].value_counts().idxmax()
    top_age = filtered["AgeGroup"].value_counts().idxmax()

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Leading Category", str(top_category))
    c2.metric("Popular Level", str(top_level))
    c3.metric("Popular Course Type", str(top_type))
    c4.metric("Largest Age Group", str(top_age))

    st.markdown("#### Data-Based Findings")

    st.write(
        f"• **{top_category}** has the highest enrollment "
        f"among the selected course categories."
    )

    st.write(
        f"• **{top_level}** is the most enrolled course level "
        f"in the selected data."
    )

    st.write(
        f"• **{top_type}** courses have the highest enrollment "
        f"among the available course types."
    )

    st.write(
        f"• **{top_age}** is the largest age group "
        f"represented in the selected enrollment records."
    )

    st.markdown("#### Business Recommendations")

    st.write(
        f"• Review learner demand when planning future "
        f"courses in the **{top_category}** category."
    )

    st.write(
        f"• Maintain suitable learning options at the "
        f"**{top_level}** level."
    )

    st.write(
        f"• Compare enrollment patterns across course types "
        f"before making pricing or marketing decisions."
    )

    st.write(
        "• Use demographic and category comparisons to "
        "understand learner interests and improve course planning."
    )

    st.caption(
        "Insights are descriptive findings from enrollment data. "
        "They do not establish causes or predict future behavior."
    )


# ---------------- DOWNLOAD FILTERED DATA ----------------

st.markdown("---")

st.subheader("Download Filtered Enrollment Data")

st.download_button(
    "⬇ Download CSV",
    filtered.to_csv(index=False).encode("utf-8"),
    "EduPro_Filtered_Enrollments.csv",
    "text/csv"
)

st.caption(
    "EduPro Learner Analytics • Python • Pandas • Streamlit • Plotly"
)
