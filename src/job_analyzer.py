
import re

SKILLS = [
    "SQL", "Python", "Excel", "Advanced Excel", "VLOOKUP",
    "Pivot Tables", "Power BI", "DAX", "Power Query", "Tableau",
    "Looker", "Pandas", "NumPy", "Matplotlib", "Seaborn",
    "Statistics", "Machine Learning", "Data Visualization",
    "Data Cleaning", "ETL", "AWS", "Azure", "GCP",
    "PostgreSQL", "MySQL", "SQL Server", "Snowflake",
    "Databricks", "Apache Spark", "Apache Airflow", "dbt",
    "Git", "R", "Data Warehousing"
]


def analyze_job_description(description):

    if not description:
        return []

    found_skills = []

    text = description.lower()

    for skill in SKILLS:
        pattern = r"\b" + re.escape(skill.lower()) + r"\b"

        if re.search(pattern, text):
            found_skills.append(skill)

    return found_skills
