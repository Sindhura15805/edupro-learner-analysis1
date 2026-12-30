import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="EduPro Learner Analytics", page_icon="🎓", layout="wide")

PASTEL_COLORS = ["#BFA2DB", "#E8AFCB", "#C8A2E8", "#F4B6D2", "#AFA2D5", "#E7C6E8"]

def style_chart(fig):
    fig.update_layout(
        colorway=PASTEL_COLORS,
        paper_bgcolor="#FFF0F6",
        plot_bgcolor="#FFF0F6",
        font_color="#80549B",
        title_font_color="#80549B",
        xaxis=dict(gridcolor="#EADCF5"),
        yaxis=dict(gridcolor="#EADCF5")
    )
    return fig

st.markdown("""
<style>
.block-container {
    padding-top: 1.2rem;
    max-width: 1450px;
    background-color: #FFF0F6;
}
.hero {
    padding: 1.25rem 1.5rem;
    border-radius: 15px;
    color: white;
    background: linear-gradient(110deg,#E8AFCB,#BFA2DB);
    margin-bottom: 1rem;
}
.hero h1 {color: white; margin: 0;}
.hero p {color: #FFF5FC; margin: .35rem 0 0;}
div[data-testid="stMetric"] {
    background: #FCE4EC;
    padding: 12px;
    border-radius: 12px;
    border: 1px solid #D8B4F8;
}
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg,#FCE4EC,#EDE0FF);
}
h1, h2, h3 {color: #80549B;}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
<h1>🎓 EduPro — Learner Analysis and Course Insights</h1>
<p>Descriptive analysis of learner demographics, course preferences and enrollment behaviour.</p>
</div>
""", unsafe_allow_html=True)

@st.cache_data
def load_data(uploaded_file=None):
    source = uploaded_file if uploaded_file is not None else "EduPro Online Platform.xlsx"
    users = pd.read_excel(source, sheet_name="Users")
    courses = pd.read_excel(source, sheet_name="Courses")
    transactions = pd.read_excel(source, sheet_name="Transactions")

    df = transactions.merge(users, on="UserID", how="left").merge(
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
            df["TransactionDate"], errors="coerce"
        )

    return df

st.sidebar.header("📂 Data Source")
uploaded_workbook = st.sidebar.file_uploader(
    "Upload an EduPro Excel workbook",
    type=["xlsx"],
    help="Workbook should contain Users, Courses and Transactions sheets."
)

try:
    data = load_data(uploaded_workbook)
except Exception as e:
    st.error(
        f"Could not load workbook. Place EduPro Online Platform.xlsx beside "
        f"app.py or upload a compatible workbook. Details: {e}"
    )
    st.stop()

age_order = ["<18", "18-25", "26-35", "36-45", "45+", "Unknown"]
ages = [x for x in age_order if x in data["AgeGroup"].unique()]

st.sidebar.header("🔎 Filters")

gender_options = sorted(data["Gender"].dropna().unique())
category_options = sorted(data["CourseCategory"].dropna().unique())
level_options = sorted(data["CourseLevel"].dropna().unique())
type_options = sorted(data["CourseType"].dropna().unique())

age_f = st.sidebar.multiselect("Age Group", ages, default=ages)
gender_f = st.sidebar.multiselect("Gender", gender_options, default=gender_options)
cat_f = st.sidebar.multiselect("Course Category", category_options, default=category_options)
level_f = st.sidebar.multiselect("Course Level", level_options, default=level_options)
type_f = st.sidebar.multiselect("Course Type", type_options, default=type_options)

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
    st.warning("No records match the selected filters.")
    st.stop()

# Metrics
enrollments = len(df)
learners = df["UserID"].nunique()
unique_courses_per_learner = df.groupby("UserID")["CourseID"].nunique()
avg_courses = unique_courses_per_learner.mean() if len(unique_courses_per_learner) else 0
popular_category = df["CourseCategory"].value_counts().idxmax()

k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Enrollments", f"{enrollments:,}")
k2.metric("Unique Learners", f"{learners:,}")
k3.metric("Avg. Unique Courses / Learner", f"{avg_courses:.2f}")
k4.metric("Most Popular Category", str(popular_category))

st.caption(
    "Learners are unique people. Enrollments are course-registration records; "
    "one learner can have several enrollments."
)

# Learner Demographics
st.header("👥 Learner Demographics")
c1, c2 = st.columns(2)

with c1:
    d = df.groupby("AgeGroup")["UserID"].nunique().reindex(
        [a for a in age_order if a in age_f], fill_value=0
    ).rename_axis("Age Group").reset_index(name="Unique Learners")

    fig = px.bar(
        d, x="Age Group", y="Unique Learners",
        text="Unique Learners", title="Learners by Age Group"
    )
    style_chart(fig)
    st.plotly_chart(fig, use_container_width=True)

with c2:
    d = df.groupby("Gender")["UserID"].nunique().rename_axis(
        "Gender"
    ).reset_index(name="Unique Learners")

    fig = px.bar(
        d, x="Gender", y="Unique Learners",
        text="Unique Learners", title="Gender Participation"
    )
    style_chart(fig)
    st.plotly_chart(fig, use_container_width=True)

# Age-wise Enrollment
st.header("📈 Age-wise Enrollment")

d = df.groupby("AgeGroup").size().reindex(
    [a for a in age_order if a in age_f], fill_value=0
).rename_axis("Age Group").reset_index(name="Enrollments")

fig = px.bar(
    d, x="Age Group", y="Enrollments",
    text="Enrollments", title="Enrollments Across Age Groups"
)
style_chart(fig)
st.plotly_chart(fig, use_container_width=True)

# Course Preferences
st.header("📚 Course Preferences")
c1, c2 = st.columns(2)

with c1:
    d = df["CourseCategory"].value_counts().rename_axis(
        "Course Category"
    ).reset_index(name="Enrollments")

    fig = px.bar(
        d, x="Enrollments", y="Course Category",
        orientation="h", title="Course Category Popularity"
    )
    style_chart(fig)
    st.plotly_chart(fig, use_container_width=True)

with c2:
    d = df["CourseLevel"].value_counts().rename_axis(
        "Course Level"
    ).reset_index(name="Enrollments")

    fig = px.bar(
        d, x="Enrollments", y="Course Level",
        orientation="h", title="Course Level Preference"
    )
    style_chart(fig)
    st.plotly_chart(fig, use_container_width=True)

c1, c2 = st.columns(2)

with c1:
    d = df["CourseType"].value_counts().rename_axis(
        "Course Type"
    ).reset_index(name="Enrollments")

    fig = px.pie(
        d, names="Course Type", values="Enrollments",
        hole=.45, title="Course Type Popularity — Free vs Paid"
    )
    fig.update_traces(marker=dict(colors=PASTEL_COLORS))
    style_chart(fig)
    st.plotly_chart(fig, use_container_width=True)

with c2:
    d = df.groupby("CourseName").size().sort_values(
        ascending=False
    ).head(10).sort_values().rename_axis("Course").reset_index(
        name="Enrollments"
    )

    fig = px.bar(
        d, x="Enrollments", y="Course",
        orientation="h", title="Top 10 Courses by Enrollment"
    )
    style_chart(fig)
    st.plotly_chart(fig, use_container_width=True)

# Demographic Course Preferences
st.header("🔥 Demographic Course Preferences")
c1, c2 = st.columns(2)

with c1:
    d = pd.crosstab(df["AgeGroup"], df["CourseCategory"]).reindex(
        [a for a in age_order if a in age_f], fill_value=0
    )

    fig = px.imshow(
        d, text_auto=True, aspect="auto",
        title="Age Group vs Course Category",
        labels={"x": "Course Category", "y": "Age Group", "color": "Enrollments"},
        color_continuous_scale=["#FCE4EC", "#D8B4F8", "#A78BCA"]
    )
    style_chart(fig)
    st.plotly_chart(fig, use_container_width=True)

with c2:
    d = pd.crosstab(df["Gender"], df["CourseLevel"]).reset_index()
    levels = [x for x in d.columns if x != "Gender"]

    fig = px.bar(
        d, x="Gender", y=levels, barmode="group",
        title="Gender vs Course Level"
    )
    style_chart(fig)
    st.plotly_chart(fig, use_container_width=True)

# Learner Behavior
st.header("📊 Learner Behavior")

counts = df.groupby("UserID").size()
unique_counts = df.groupby("UserID")["CourseID"].nunique()

a, b, c = st.columns(3)
a.metric("Average Enrollments / Learner", f"{counts.mean():.2f}" if len(counts) else "0")
b.metric("Maximum Enrollments by One Learner", f"{int(counts.max())}" if len(counts) else "0")
c.metric("Learners with 2+ Unique Courses", f"{int((unique_counts > 1).sum()):,}")

d = counts.sort_values(ascending=False).head(10).rename_axis(
    "UserID"
).reset_index(name="Enrollments")

fig = px.bar(
    d, x="UserID", y="Enrollments",
    title="Top 10 Active Learners", text="Enrollments"
)
style_chart(fig)
st.plotly_chart(fig, use_container_width=True)

d = pd.crosstab(df["AgeGroup"], df["CourseLevel"]).reindex(
    [a for a in age_order if a in age_f], fill_value=0
).reset_index()

levels = [x for x in d.columns if x != "AgeGroup"]

fig = px.bar(
    d, x="AgeGroup", y=levels, barmode="group",
    title="Course Level Preference by Age Group"
)
style_chart(fig)
st.plotly_chart(fig, use_container_width=True)

# Additional Analysis
st.header("🆕 Additional Analysis")

if "TransactionDate" in df.columns and df["TransactionDate"].notna().any():
    monthly_df = df.dropna(subset=["TransactionDate"]).copy()
    monthly_df["Month"] = monthly_df["TransactionDate"].dt.to_period(
        "M"
    ).dt.to_timestamp()

    monthly = monthly_df.groupby("Month").size().rename(
        "Enrollments"
    ).reset_index()

    fig = px.line(
        monthly, x="Month", y="Enrollments",
        markers=True, title="Monthly Enrollment Trend"
    )
    fig.update_traces(line_color="#D88AB5", marker_color="#B99AE0")
    style_chart(fig)
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info(
        "Monthly trend is unavailable because the filtered records "
        "do not contain valid transaction dates."
    )

freq = counts.value_counts().sort_index().rename_axis(
    "Enrollments per Learner"
).reset_index(name="Number of Learners")

fig = px.bar(
    freq, x="Enrollments per Learner", y="Number of Learners",
    title="Learner Enrollment Frequency"
)
style_chart(fig)
st.plotly_chart(fig, use_container_width=True)

st.subheader("Course Enrollment Detail")

summary = df.groupby(
    ["CourseName", "CourseCategory", "CourseLevel", "CourseType"]
).size().rename("Enrollments").reset_index().sort_values(
    "Enrollments", ascending=False
)

st.dataframe(summary, use_container_width=True, hide_index=True)

st.download_button(
    "Download course summary as CSV",
    summary.to_csv(index=False).encode("utf-8"),
    file_name="edupro_course_summary.csv",
    mime="text/csv"
)

# Data Quality Checks
st.header("🧹 Data Quality Checks")
st.write(
    "These checks help identify missing or incomplete data in the dataset."
)

missing_values = df.isnull().sum()
missing_values = missing_values[missing_values > 0]

if len(missing_values) > 0:
    st.subheader("Missing Values")
    missing_df = missing_values.rename("Missing Count").reset_index()
    missing_df = missing_df.rename(columns={"index": "Column"})
    st.dataframe(missing_df, use_container_width=True, hide_index=True)
else:
    st.success("No missing values found in the filtered dataset.")

st.metric("Total Missing Values", int(df.isnull().sum().sum()))

# Key Insights
st.header("💡 Key Insights and Recommendations")
st.subheader("Key Insights")

st.write(f"- The most popular course category is **{popular_category}**.")
st.write(f"- The platform has **{learners:,} unique learners** and **{enrollments:,} total enrollments**.")
st.write(f"- Each learner enrolls in an average of **{avg_courses:.2f} unique courses**.")

st.subheader("Recommendations")
st.write("- Promote popular course categories to attract more learners.")
st.write("- Offer beginner-friendly courses to encourage new learners.")
st.write("- Analyze learner enrollment behavior to improve course recommendations.")
st.write("- Monitor monthly enrollment trends to plan future courses.")

# Learner Explorer
st.header("🧑‍🎓 Learner Explorer")
st.caption(
    "Admin-style learner lookup using the enrollment data currently loaded "
    "and selected by the dashboard filters."
)

learner_ids = sorted(df["UserID"].dropna().astype(str).unique())

if learner_ids:
    selected_learner = st.selectbox("Search learner by UserID", learner_ids)

    learner_rows = df[df["UserID"].astype(str) == selected_learner].copy()

    learner_info_cols = [
        c for c in ["UserID", "Age", "AgeGroup", "Gender"]
        if c in learner_rows.columns
    ]

    learner_info = learner_rows[learner_info_cols].drop_duplicates().head(1)

    if not learner_info.empty:
        st.dataframe(learner_info, use_container_width=True, hide_index=True)

    learner_courses = learner_rows[
        [
            c for c in [
                "CourseName", "CourseCategory", "CourseLevel",
                "CourseType", "TransactionDate"
            ] if c in learner_rows.columns
        ]
    ].drop_duplicates()

    st.write(
        f"**Course enrollments found:** {len(learner_rows)} | "
        f"**Distinct courses:** {learner_rows['CourseID'].nunique()}"
    )

    st.dataframe(learner_courses, use_container_width=True, hide_index=True)
else:
    st.info("No learner IDs available in the current filtered data.")

# Course Discovery Suggestions
st.header("✨ Course Discovery Suggestions")
st.caption(
    "Simple data-driven suggestions based on the most-enrolled categories "
    "and levels in the selected dataset; this is not a trained AI model."
)

if not df.empty:
    top_categories = df["CourseCategory"].value_counts().head(3)
    top_levels = df["CourseLevel"].value_counts().head(2)

    rec1, rec2 = st.columns(2)

    with rec1:
        st.subheader("Popular categories to explore")
        for category, count in top_categories.items():
            st.write(f"📚 **{category}** — {count:,} enrollments")

    with rec2:
        st.subheader("Popular course levels")
        for level, count in top_levels.items():
            st.write(f"🎯 **{level}** — {count:,} enrollments")

    st.info(
        "For a personalized recommendation system, learner interests and "
        "course completion/ratings data would be needed. These suggestions "
        "summarize current enrollment trends."
    )

# Export Current Analysis
st.header("📥 Export Current Analysis")

st.write(
    "Download the records after applying the sidebar filters, "
    "so an administrator can review or reuse the selected analysis."
)

export_csv = df.to_csv(index=False).encode("utf-8-sig")

st.download_button(
    "Download filtered learner-enrollment data (CSV)",
    export_csv,
    file_name="edupro_filtered_analysis.csv",
    mime="text/csv"
)

# Conclusion
st.header("✅ Conclusion")
st.write(
    "EduPro Learner Analysis provides insights into learner demographics, "
    "course preferences, enrollment behavior and platform engagement. "
    "These findings can help improve course offerings and learner experience."
)
