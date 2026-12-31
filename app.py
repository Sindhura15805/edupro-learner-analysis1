import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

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

# -------------------- SMART BUSINESS RECOMMENDATION --------------------
st.header("💡 Smart Business Recommendation")

# Demand is calculated from the currently filtered enrollment data
category_demand = (
    df.groupby("CourseCategory")
    .size()
    .reset_index(name="Enrollments")
)

# Supply is calculated from the full course catalog
if "CourseCategory" in courses_raw.columns:
    category_column = "CourseCategory"
else:
    category_column = "Category"

category_supply = (
    courses_raw.groupby(category_column)["CourseID"]
    .nunique()
    .reset_index(name="Available Courses")
)

category_supply.columns = ["CourseCategory", "Available Courses"]

# Compare demand with available courses
business_analysis = category_demand.merge(
    category_supply,
    on="CourseCategory",
    how="left"
)

business_analysis["Available Courses"] = (
    business_analysis["Available Courses"].fillna(0)
)

business_analysis["Demand per Course"] = (
    business_analysis["Enrollments"]
    / business_analysis["Available Courses"].replace(0, np.nan)
)

business_analysis = business_analysis.dropna(
    subset=["Demand per Course"]
)

business_analysis = business_analysis.sort_values(
    "Demand per Course",
    ascending=False
)

if not business_analysis.empty:

    opportunity = business_analysis.iloc[0]

    st.subheader("Course Expansion Opportunity")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Recommended Category",
        opportunity["CourseCategory"]
    )

    col2.metric(
        "Filtered Enrollments",
        int(opportunity["Enrollments"])
    )

    col3.metric(
        "Available Courses",
        int(opportunity["Available Courses"])
    )

    st.markdown("### Business Recommendation")

    st.success(
        f"Based on the currently selected filters, "
        f"**{opportunity['CourseCategory']}** has the highest "
        f"enrollment demand per available course. "
        f"EduPro could consider expanding its course offerings "
        f"in this category to better serve learner interest."
    )

    st.subheader("Category Demand Analysis")

    fig = px.bar(
        business_analysis,
        x="CourseCategory",
        y="Enrollments",
        title="Enrollment Demand by Course Category",
        text="Enrollments",
        color_discrete_sequence=[LAVENDER]
    )

    fig.update_layout(
        plot_bgcolor="white",
        paper_bgcolor="white",
        font_color=DARK_PURPLE
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.subheader("Business Analysis Table")

    st.dataframe(
        business_analysis,
        use_container_width=True,
        hide_index=True
    )

else:

    st.info(
        "Not enough course availability data to generate "
        "a business expansion recommendation."
    )

st.caption(
    "Business recommendations dynamically update according to the selected "
    "age group, gender, category, course level and course type filters. "
    "Demand per course is an indicator, not proof of unmet demand."
)

# -------------------- KEY INSIGHTS --------------------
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

# -------------------- STRATEGIC RECOMMENDATIONS --------------------
st.header("🎯 Strategic Recommendations")

st.markdown(f"""
1. Review course availability and content in **{cat_top}**, the leading category in the selected data.
2. Make learning pathways clear around **{level_top}** courses and related next-level options.
3. Evaluate the learner experience for the most common age group, **{age_top}**, while avoiding assumptions that age causes course preference.
4. Review the balance of **{type_top}** enrollments alongside revenue and completion data before making pricing decisions.
5. Continue monitoring enrollment trends as new transactions are added.
""")

st.info(
    "EduPro provides learner insights and business recommendations based on "
    "enrollment patterns and course availability. Recommendations update "
    "automatically when dashboard filters change."
)

# -------------------- CONCLUSION --------------------
st.header("🏁 Conclusion")

st.write(
    "EduPro combines learner, course and transaction data to understand demographics, "
    "course preferences and enrollment behaviour. It presents descriptive insights "
    "through interactive charts and filters, and provides a dynamic business "
    "recommendation feature to identify course expansion opportunities."
)

st.caption(
    "EduPro — Learner Analysis and Course Insights | "
    "Python · Pandas · Plotly Express · Streamlit"
)
