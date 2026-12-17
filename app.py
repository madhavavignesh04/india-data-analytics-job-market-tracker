
import os
import re
from datetime import datetime

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from src.job_analyzer import analyze_job_description


# --------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------
st.set_page_config(
    page_title="India Data & Analytics Job Market Tracker",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --------------------------------------------------
# THEME / CSS
# --------------------------------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background:
        radial-gradient(circle at 10% 0%, #142447 0%, transparent 30%),
        linear-gradient(135deg, #080d1a 0%, #0b1220 55%, #101a2d 100%);
    color: #edf3ff;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1500px;
}

[data-testid="stSidebar"] {
    background: #0c1425;
    border-right: 1px solid #243451;
}

[data-testid="stMetric"] {
    background: linear-gradient(145deg, #17243b, #101a2d);
    border: 1px solid #293b59;
    padding: 18px;
    border-radius: 16px;
}

[data-testid="stMetricLabel"] {
    color: #a9bad4;
}

[data-testid="stMetricValue"] {
    color: #ffffff;
}

h1, h2, h3 {
    color: #f4f7ff !important;
}

p, label, .stCaption {
    color: #b8c6dc;
}

div[data-testid="stTabs"] button {
    font-weight: 700;
}

div[data-testid="stTabs"] button[aria-selected="true"] {
    color: #59b8ff;
}

.insight-card {
    background: linear-gradient(135deg, #172943, #101b30);
    border: 1px solid #2b4569;
    padding: 20px;
    border-radius: 16px;
    margin-bottom: 12px;
}

.insight-title {
    color: #65c5ff;
    font-size: 13px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 1px;
}

.insight-text {
    color: #f2f6ff;
    font-size: 16px;
    line-height: 1.6;
}

.small-note {
    color: #8fa4c2;
    font-size: 12px;
}

div.stButton > button {
    border-radius: 10px;
    border: 1px solid #34547b;
    background: #172b49;
    color: white;
    font-weight: 600;
}

div.stButton > button:hover {
    border-color: #58baff;
    color: #58baff;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# DATA LOADING
# --------------------------------------------------
@st.cache_data
def load_data():
    jobs = pd.read_csv("data/jobs.csv")
    skills = pd.read_csv("data/job_skills.csv")

    jobs.columns = jobs.columns.str.strip()
    skills.columns = skills.columns.str.strip()

    if "job_id" in jobs.columns:
        jobs["job_id"] = jobs["job_id"].astype(str)

    if "job_id" in skills.columns:
        skills["job_id"] = skills["job_id"].astype(str)

    if "posted_date" in jobs.columns:
        jobs["posted_date"] = pd.to_datetime(
            jobs["posted_date"], errors="coerce"
        )

    for col in ["salary_min", "salary_max"]:
        if col in jobs.columns:
            jobs[col] = pd.to_numeric(
                jobs[col], errors="coerce"
            )

    if "title" in jobs.columns:
        jobs["title"] = jobs["title"].fillna("Unknown")

    for col in ["company", "location", "city_searched"]:
        if col in jobs.columns:
            jobs[col] = jobs[col].fillna("Not specified")

    if "role_category" in jobs.columns:
        jobs["role_category"] = jobs["role_category"].fillna(
            "Other Analytics Roles"
        )

    if "skill" in skills.columns:
        skills["skill"] = skills["skill"].astype(str).str.strip()

    if "role_category" in jobs.columns:
        counts = jobs["role_category"].value_counts()
        small = counts[counts < 10].index
        jobs.loc[jobs["role_category"].isin(small), "role_category"] = "Other Analytics Roles"

    jobs = jobs.drop_duplicates(subset=["job_id"])
    skills = skills.drop_duplicates(subset=["job_id", "skill"])

    return jobs, skills


try:
    jobs, skills = load_data()
except Exception as e:
    st.error("Unable to load project data.")
    st.write("Please check data/jobs.csv and data/job_skills.csv.")
    st.exception(e)
    st.stop()


# --------------------------------------------------
# REQUIRED COLUMNS
# --------------------------------------------------
required_jobs = [
    "job_id", "title", "company", "location",
    "city_searched", "role_category", "url"
]

missing = [c for c in required_jobs if c not in jobs.columns]

if missing:
    st.error(f"Missing columns in jobs.csv: {missing}")
    st.stop()

if not {"job_id", "skill"}.issubset(skills.columns):
    st.error("job_skills.csv must contain job_id and skill columns.")
    st.stop()


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------
def format_number(value):
    return f"{int(value):,}"


def make_chart(fig, height=380):
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#dce8fa", family="Inter"),
        margin=dict(l=20, r=20, t=55, b=20),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            font=dict(color="#c8d7ec")
        )
    )
    fig.update_xaxes(
        gridcolor="#263650",
        zerolinecolor="#263650"
    )
    fig.update_yaxes(
        gridcolor="#263650",
        zerolinecolor="#263650"
    )
    return fig


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------
st.sidebar.markdown("## 📊 Job Intelligence")
st.sidebar.caption("India • Data & Analytics Market")

if st.sidebar.button("↻ Reset all filters", width="stretch"):
    for key in [
        "city_filter", "role_filter",
        "entry_filter", "search_filter"
    ]:
        st.session_state.pop(key, None)
    st.rerun()

cities = sorted(
    jobs["city_searched"].dropna().unique().tolist()
)

roles = sorted(
    jobs["role_category"].dropna().unique().tolist()
)

selected_cities = st.sidebar.multiselect(
    "📍 Select Cities",
    cities,
    default=cities,
    key="city_filter"
)

selected_roles = st.sidebar.multiselect(
    "💼 Select Job Roles",
    roles,
    default=roles,
    key="role_filter"
)

entry_only = st.sidebar.checkbox(
    "🎓 Entry-level / Fresher friendly only",
    key="entry_filter"
)

search_text = st.sidebar.text_input(
    "🔎 Search title or company",
    key="search_filter"
)

st.sidebar.divider()

st.sidebar.markdown("### About this data")
st.sidebar.caption("Source: Adzuna API")
st.sidebar.caption("Current sample: Data Analyst searches")
st.sidebar.caption("Cities: Chennai, Bangalore, Hyderabad, Pune, Mumbai")
st.sidebar.caption("This is a collected sample, not the complete Indian job market.")

if os.path.exists("data/jobs.csv"):
    modified = datetime.fromtimestamp(
        os.path.getmtime("data/jobs.csv")
    )
    st.sidebar.caption(
        f"Last updated: {modified:%d %b %Y, %I:%M %p}"
    )


# --------------------------------------------------
# FILTER DATA
# --------------------------------------------------
filtered = jobs[
    jobs["city_searched"].isin(selected_cities)
    & jobs["role_category"].isin(selected_roles)
].copy()

if entry_only:
    pattern = (
        r"junior|fresher|entry|intern|trainee|associate|"
        r"0\s*[-–]\s*2|graduate"
    )
    filtered = filtered[
                filtered["title"].str.contains(
            pattern, case=False, na=False, regex=True
        )
    ]

if search_text.strip():
    search_pattern = re.escape(search_text.strip())
    mask = (
        filtered["title"].str.contains(
            search_pattern, case=False, na=False
        )
        | filtered["company"].str.contains(
            search_pattern, case=False, na=False
        )
    )
    filtered = filtered[mask]

filtered_ids = set(filtered["job_id"].astype(str))

filtered_skills = skills[
    skills["job_id"].isin(filtered_ids)
].copy()


# --------------------------------------------------
# SKILL ANALYSIS
# --------------------------------------------------
if len(filtered) > 0 and len(filtered_skills) > 0:
    skill_counts = (
        filtered_skills.groupby("skill")["job_id"]
        .nunique()
        .sort_values(ascending=False)
    )

    skill_data = skill_counts.reset_index()
    skill_data.columns = ["Skill", "Jobs"]

    jobs_with_skills = filtered_skills["job_id"].nunique()

    skill_data["% of Postings (Lower Bound)"] = (
        skill_data["Jobs"] / max(jobs_with_skills, 1) * 100
    )

    skill_data = skill_data.sort_values(
        "% of Postings (Lower Bound)", ascending=False
    )
else:
    skill_data = pd.DataFrame(
        columns=["Skill", "Jobs", "% of Postings (Lower Bound)"]
    )


# --------------------------------------------------
# HEADER
# --------------------------------------------------
st.markdown("# India Data & Analytics Job Market Tracker")
st.markdown(
    "### Explore hiring demand • Discover skills • Find opportunities"
)

st.caption(
    "An interactive analysis of collected Data & Analytics job postings "
    "across five Indian cities."
)

st.divider()


# --------------------------------------------------
# KPI SECTION
# --------------------------------------------------
total_jobs = len(filtered)
total_companies = filtered["company"].nunique()
total_cities = filtered["city_searched"].nunique()
total_skills = filtered_skills["skill"].nunique()
jobs_with_skills = filtered_skills["job_id"].nunique()
skill_coverage = (jobs_with_skills / total_jobs * 100) if total_jobs else 0

c1, c2, c3, c4, c5 = st.columns(5)

c1.metric("Total Job Postings", format_number(total_jobs))
c2.metric("Hiring Companies", format_number(total_companies))
c3.metric("Cities Covered", format_number(total_cities))
c4.metric("Skills Identified", format_number(total_skills))
c5.metric("Jobs with Skills Detected", f"{skill_coverage:.1f}%")
st.caption(
    f"Showing {total_jobs:,} postings after applying the selected filters."
)


if total_jobs == 0:
    st.warning("No jobs match these filters. Please reset or change your filters.")
    st.stop()


# --------------------------------------------------
# TABS
# --------------------------------------------------
overview_tab, skills_tab, jobs_tab, compare_tab = st.tabs([
    "🏠 Overview",
    "🧠 Skills Intelligence",
    "💼 Job Explorer",
    "⚖️ Compare & Insights"
])


# ==================================================
# OVERVIEW TAB
# ==================================================
with overview_tab:

    st.subheader("Market Overview")

    # City demand
    city_data = (
        filtered.groupby("city_searched")
        .size()
        .reset_index(name="Jobs")
        .sort_values("Jobs", ascending=False)
    )

    # Role demand
    role_data = (
        filtered.groupby("role_category")
        .size()
        .reset_index(name="Jobs")
        .sort_values("Jobs", ascending=False)
    )

    col1, col2 = st.columns(2)

    with col1:
        fig = px.bar(
            city_data,
            x="city_searched",
            y="Jobs",
            text="Jobs",
            title="Job Demand by City",
        )
        fig.update_traces(marker_color="#3B82F6", textposition="outside")
        st.plotly_chart(
            make_chart(fig),
            width="stretch",
            config={"displayModeBar": False}
        )

    with col2:
        role_data["Share (%)"] = (role_data["Jobs"] / max(total_jobs, 1) * 100).round(1)
        fig = px.bar(
            role_data,
            x="Share (%)",
            y="role_category",
            orientation="h",
            text="Share (%)",
            title="Share of Postings by Role"
        )
        fig.update_traces(marker_color="#8B5CF6")
        fig.update_layout(yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(
            make_chart(fig),
            width="stretch",
            config={"displayModeBar": False}
        )

    # Key takeaways

    # Salary Analysis
    st.markdown("---")
    st.subheader("💰 Salary Analysis by City")

    salary_data = filtered.dropna(
        subset=["salary_min"]
    ).copy()

    if not salary_data.empty:
        salary_data["salary_min"] = pd.to_numeric(
            salary_data["salary_min"], errors="coerce"
        )

        salary_data = salary_data.dropna(
            subset=["salary_min"]
        )

        if not salary_data.empty:
            salary_city = (
                salary_data.groupby("city_searched")["salary_min"]
                .mean()
                .reset_index()
            )

            salary_city["Average Salary"] = salary_city["salary_min"]

            fig = px.bar(
                salary_city,
                x="city_searched",
                y="Average Salary",
                text_auto=".2s",
                title="Average Minimum Salary by City",
                labels={
                    "city_searched": "City",
                    "Average Salary": "Average Minimum Salary"
                }
            )

            st.plotly_chart(
                fig,
                width="stretch",
                config={"displayModeBar": False}
            )

            st.caption(
                "Based only on job postings that disclose salary. "
                "Values represent average minimum salary."
            )
        else:
            st.info("Salary information is not available.")
    else:
        st.info("No salary information available for selected filters.")


    st.subheader("💡 Key Takeaways")

    top_city = city_data.iloc[0]["city_searched"]
    top_city_jobs = int(city_data.iloc[0]["Jobs"])

    top_company = (
        filtered["company"].value_counts().index[0]
        if not filtered.empty else "N/A"
    )

    top_role = role_data.iloc[0]["role_category"]

    col1, col2 = st.columns(2)

    with col1:
        st.markdown(
            f"""
            <div class="insight-card">
                <div class="insight-title">Highest demand city</div>
                <div class="insight-text">
                    {top_city} has the highest number of postings
                    in the currently selected sample ({top_city_jobs}).
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:
        st.markdown(
            f"""
            <div class="insight-card">
                <div class="insight-title">Most frequent role</div>
                <div class="insight-text">
                    {top_role} is the leading role category
                    in the filtered dataset.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.markdown(
        f"""
        <div class="insight-card">
            <div class="insight-title">Company appearing most often</div>
            <div class="insight-text">{top_company}</div>
        </div>
        """,
        unsafe_allow_html=True
    )

    if not skill_data.empty:
        top3 = skill_data.head(3)
        summary = ", ".join(
            f"{r['Skill']} ({r['% of Postings (Lower Bound)']:.1f}%)"
            for _, r in top3.iterrows()
        )

        st.info(
            "Most frequently identified skills in this filtered sample: "
            + summary
        )

    # Hiring companies
    st.subheader("Top Hiring Companies")

    company_data = (
        filtered["company"].value_counts()
        .head(10)
        .reset_index()
    )
    company_data.columns = ["Company", "Jobs"]

    fig = px.bar(
        company_data.sort_values("Jobs"),
        x="Jobs",
        y="Company",
        orientation="h",
        text="Jobs",
        title="Top 10 Companies by Posting Count",
        color="Jobs",
        color_continuous_scale="Teal"
    )

    st.plotly_chart(
        make_chart(fig, 450),
        width="stretch",
        config={"displayModeBar": False}
    )


    # Freshness - Recent 90 Days
    if "posted_date" in filtered.columns:
        cutoff = pd.Timestamp.now() - pd.Timedelta(days=90)

        recent = filtered[
            filtered["posted_date"] >= cutoff
        ].copy()

        st.caption(
            f"{len(recent)} of {len(filtered)} postings "
            "are from the last 90 days."
        )

        if not recent.empty:
            weekly = (
                recent.dropna(subset=["posted_date"])
                .set_index("posted_date")
                .resample("W")
                .size()
                .reset_index(name="Jobs")
            )

            fig = px.line(
                weekly,
                x="posted_date",
                y="Jobs",
                markers=True,
                title="Job Postings by Week (Last 90 Days)"
            )

            st.plotly_chart(
                make_chart(fig),
                width="stretch",
                config={"displayModeBar": False}
            )
        else:
            st.info("No job postings found in the last 90 days.")



# ==================================================
# SKILLS TAB
# ==================================================
with skills_tab:

    st.subheader("Skills Intelligence")

    if skill_data.empty:
        st.info("No skill records available for the selected filters.")
    else:
        st.caption(
            f"Based on {jobs_with_skills} of {len(filtered)} postings where skills were detected. "
            "Descriptions are truncated, so treat rankings as indicative and absolute percentages as a lower bound."
        )

        top_skills = skill_data.head(15).copy()

        fig = px.bar(
            top_skills.sort_values("% of Postings (Lower Bound)"),
            x="% of Postings (Lower Bound)",
            y="Skill",
            orientation="h",
            text="% of Postings (Lower Bound)",
            title="Top 15 In-Demand Skills",
            color="% of Postings (Lower Bound)",
            color_continuous_scale="Tealgrn"
        )

        fig.update_traces(
            texttemplate="%{text:.1f}%",
            textposition="outside"
        )

        st.plotly_chart(
            make_chart(fig, 550),
            width="stretch",
            config={"displayModeBar": False}
        )

        st.subheader("My Skill Gap Analysis")

        st.write(
            "Select the skills you are currently comfortable with. "
            "This comparison is based on your self-assessment."
        )

        available_skills = sorted(skill_data["Skill"].unique().tolist())

        my_skills = st.multiselect(
            "Skills I currently know",
            options=available_skills,
            default=[
                s for s in ["SQL", "Python", "Excel", "Power BI"]
                if s in available_skills
            ],
            key="my_skills"
        )

        gap_data = skill_data.head(15).copy()

        gap_data["Status"] = gap_data["Skill"].apply(
            lambda s: "I know" if s in my_skills else "To learn"
        )

        fig = px.bar(
            gap_data.sort_values("% of Postings (Lower Bound)"),
            x="% of Postings (Lower Bound)",
            y="Skill",
            orientation="h",
            color="Status",
            text="% of Postings (Lower Bound)",
            color_discrete_map={
                "I know": "#10B981",
                "To learn": "#F59E0B"
            },
            title="Market Demand: My Skills vs Skills to Learn"
        )

        fig.update_traces(
            texttemplate="%{text:.1f}%",
            textposition="outside"
        )

        st.plotly_chart(
            make_chart(fig, 520),
            width="stretch",
            config={"displayModeBar": False}
        )

        # Role skill heatmap
        st.subheader("Role vs Skill Heatmap")

        role_skill = filtered_skills.merge(
            filtered[["job_id", "role_category"]],
            on="job_id",
            how="inner"
        )

        has_skill = (
            role_skill.groupby("role_category")["job_id"]
            .nunique()
        )

        small_roles = has_skill[has_skill < 10].index.tolist()

        role_skill["Role"] = role_skill["role_category"].apply(
            lambda x: "Other Analytics Roles" if x in small_roles else x
        )

        heat = (
            role_skill.groupby(["Role", "skill"])["job_id"]
            .nunique()
            .reset_index(name="mentions")
        )

        role_job_counts = (
            filtered.assign(
                Role=filtered["role_category"].apply(
                    lambda x: "Other Analytics Roles" if x in small_roles else x
                )
            )
            .groupby("Role")["job_id"]
            .nunique()
        )

        heat["percentage"] = (
            heat["mentions"] / heat["Role"].map(role_job_counts) * 100
        ).round(1)

        top10 = skill_data.head(10)["Skill"].tolist()

        pivot = heat.pivot(
            index="Role",
            columns="skill",
            values="percentage"
        ).fillna(0)

        pivot = pivot[[c for c in top10 if c in pivot.columns]]

        if small_roles:
            st.caption(
                "Small-sample warning: Some role categories have fewer than 10 postings and are grouped into Other Analytics Roles."
            )

        if not pivot.empty:
            fig = px.imshow(
                pivot,
                text_auto=".0f",
                aspect="auto",
                color_continuous_scale="Viridis",
                title="Skill Detection by Role (%)"
            )

            st.plotly_chart(
                make_chart(fig, 450),
                width="stretch",
                config={"displayModeBar": False}
            )

        st.subheader("Skill Data Table")
        st.dataframe(
            skill_data,
            width="stretch",
            hide_index=True
        )


# ==================================================
# JOB EXPLORER TAB
# ==================================================
with jobs_tab:

    st.subheader("Job Explorer")
    st.caption("Search and explore individual job postings.")

    job_view = filtered.copy()

    if "posted_date" in job_view.columns:
        job_view = job_view.sort_values(
            "posted_date", ascending=False, na_position="last"
        )

    display_columns = [
        "title", "company", "location",
        "city_searched", "role_category"
    ]

    if "posted_date" in job_view.columns:
        display_columns.append("posted_date")

    if "salary_min" in job_view.columns:
        display_columns.append("salary_min")

    if "salary_max" in job_view.columns:
        display_columns.append("salary_max")

    st.metric("Matching Jobs", format_number(len(job_view)))

    st.dataframe(
        job_view[display_columns],
        width="stretch",
        hide_index=True,
        column_config={
            "posted_date": st.column_config.DateColumn(
                "Posted Date",
                format="DD MMM YYYY"
            ),
            "salary_min": st.column_config.NumberColumn(
                "Minimum Salary",
                format="₹%d"
            ),
            "salary_max": st.column_config.NumberColumn(
                "Maximum Salary",
                format="₹%d"
            )
        }
    )

    st.subheader("Open Job Details")

    job_options = job_view["job_id"].astype(str).tolist()

    if job_options:
        selected_job_id = st.selectbox(
            "Select a job posting",
            options=job_options,
            format_func=lambda x: (
                str(
                    job_view.loc[
                        job_view["job_id"].astype(str) == x,
                        "title"
                    ].iloc[0]
                )
                + " — "
                + str(
                    job_view.loc[
                        job_view["job_id"].astype(str) == x,
                        "company"
                    ].iloc[0]
                )
            )
        )

        selected_job = job_view[
            job_view["job_id"].astype(str) == selected_job_id
        ].iloc[0]

        st.markdown(
            f"""
            <div class="insight-card">
                <div class="insight-title">Job Details</div>
                <div class="insight-text">
                    <b>{selected_job['title']}</b><br>
                    Company: {selected_job['company']}<br>
                    Location: {selected_job['location']}<br>
                    City searched: {selected_job['city_searched']}<br>
                    Role: {selected_job['role_category']}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )


        st.subheader("Required Skills")

        selected_skills = skills[
            skills["job_id"].astype(str) == selected_job_id
        ]["skill"].dropna().unique().tolist()

        if selected_skills:
            st.write(" | ".join(selected_skills))
        else:
            st.info("No extracted skills available for this job.")

        if pd.notna(selected_job["url"]) and str(
            selected_job["url"]
        ).startswith(("http://", "https://")):
            st.link_button(
                "↗ View Original Job Posting",
                selected_job["url"]
            )
        else:
            st.caption("Original job URL is not available.")

    csv_data = job_view.to_csv(index=False).encode("utf-8")

    st.download_button(
        "⬇ Download Filtered Jobs CSV",
        data=csv_data,
        file_name="filtered_job_postings.csv",
        mime="text/csv"
    )


# ==================================================
# COMPARE & INSIGHTS TAB
# ==================================================
with compare_tab:

    st.subheader("Compare Cities")

    city_compare = (
        filtered.groupby("city_searched")
        .size()
        .reset_index(name="Jobs")
        .sort_values("Jobs", ascending=False)
    )

    if len(city_compare) >= 2:
        selected_compare = st.multiselect(
            "Choose cities to compare",
            options=city_compare["city_searched"].tolist(),
            default=city_compare["city_searched"].head(2).tolist()
        )

        comparison = city_compare[
            city_compare["city_searched"].isin(selected_compare)
        ]

        fig = px.bar(
            comparison,
            x="city_searched",
            y="Jobs",
            text="Jobs",
            color="city_searched",
            title="City-wise Job Comparison"
        )

        st.plotly_chart(
            make_chart(fig),
            width="stretch",
            config={"displayModeBar": False}
        )
    else:
        st.info("Select at least two cities in the sidebar to compare.")

    st.divider()

    st.subheader("Salary Data Availability")

    salary_available = (
        filtered["salary_min"].notna().sum()
        if "salary_min" in filtered.columns else 0
    )

    salary_pct = (
        salary_available / len(filtered) * 100
        if len(filtered) else 0
    )

    s1, s2 = st.columns(2)

    s1.metric(
        "Jobs with salary information",
        f"{salary_available:,}"
    )

    s2.metric(
        "Salary disclosure rate",
        f"{salary_pct:.1f}%"
    )

    st.caption(
        "Salary information is missing for many postings. "
        "This percentage measures disclosure in the selected sample, "
        "not actual salary competitiveness."
    )

    with st.expander("View salary records"):
        if salary_available > 0:
            salary_rows = filtered[
                filtered["salary_min"].notna()
            ].copy()

            salary_columns = [
                c for c in [
                    "title", "company", "city_searched",
                    "salary_min", "salary_max",
                    "salary_is_predicted"
                ]
                if c in salary_rows.columns
            ]

            st.dataframe(
                salary_rows[salary_columns],
                width="stretch",
                hide_index=True
            )
        else:
            st.info("No salary information is available in this selection.")

    st.divider()

    st.subheader("Data Limitations")

    st.markdown("""
    - The dashboard uses a collected Adzuna API sample, not every job in India.
    - Records come from searches for data and analytics roles across five cities; Data Analyst postings dominate this sample.
    - Skills were detected in only a subset of postings because job descriptions are truncated. The displayed percentages are lower-bound estimates.
    - Salary information is available only for a subset of postings; predicted salaries are excluded from salary analysis.
    - Entry-level filtering is title-keyword based; it does not verify experience requirements.
    - Job postings may expire or become unavailable on the original website.
    """)


# --------------------------------------------------
# FOOTER
# --------------------------------------------------
st.divider()

st.markdown(
    "<p style='text-align:center;color:#8296b5;'>"
    "India Data & Analytics Job Market Tracker Dashboard · "
    "Job data: Adzuna · Built with Python, Pandas, Streamlit & Plotly"
    "</p>",
    unsafe_allow_html=True
)
