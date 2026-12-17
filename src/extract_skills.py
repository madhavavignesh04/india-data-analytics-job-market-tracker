
import os
import re
import pandas as pd
from config import SKILLS

# Read raw job data
df = pd.read_csv("data/raw_jobs.csv")

# Ensure description column exists
if "description" not in df.columns:
    df["description"] = ""

# Combine title and description
df["text"] = (
    df["title"].fillna("") + " " +
    df["description"].fillna("")
).str.lower()

# Compile skill patterns
compiled = {
    skill: re.compile(pattern, re.IGNORECASE)
    for skill, pattern in SKILLS.items()
}

# Extract skills
pairs = []

for row in df.itertuples():
    for skill, pattern in compiled.items():
        if pattern.search(row.text):
            pairs.append({
                "job_id": row.job_id,
                "skill": skill
            })

# Save job skills
os.makedirs("data", exist_ok=True)

skills_df = pd.DataFrame(
    pairs,
    columns=["job_id", "skill"]
).drop_duplicates()

skills_df.to_csv("data/job_skills.csv", index=False)

# Clean posting date
df["posted_date"] = pd.to_datetime(
    df["posted_date"],
    errors="coerce",
    utc=True
).dt.tz_localize(None)

# Clean salary values
for column in ["salary_min", "salary_max"]:
    df.loc[df[column] == 0, column] = None

# Remove only temporary text column
# Keep description for Job Explorer
df = df.drop(columns=["text"])

# Save cleaned jobs with description
df.to_csv("data/jobs_clean.csv", index=False)

print("Skill extraction completed!")
print("Total jobs:", len(df))
print("Total job-skill pairs:", len(skills_df))
print("Unique skills found:", skills_df["skill"].nunique())
print("Descriptions available:", df["description"].notna().sum())
print("\nTop skills:")
print(skills_df["skill"].value_counts().head(10))
