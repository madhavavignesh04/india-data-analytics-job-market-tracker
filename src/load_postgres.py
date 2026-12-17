import os
import pandas as pd
import psycopg2
from dotenv import load_dotenv

load_dotenv()

conn = psycopg2.connect(
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT"),
    database=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASS")
)

cur = conn.cursor()

# Load cleaned jobs
jobs = pd.read_csv("data/jobs_clean.csv")

jobs["salary_is_predicted"] = jobs["salary_is_predicted"].map({
    1: True,
    0: False,
    "1": True,
    "0": False
})

jobs = jobs.astype(object).where(pd.notna(jobs), None)

# Insert new jobs and update existing jobs
for row in jobs.itertuples(index=False, name=None):
    cur.execute("""
        INSERT INTO jobs (
            job_id, title, role_category, role_searched,
            company, location, city_searched,
            salary_min, salary_max, salary_is_predicted,
            description, posted_date, url
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (job_id) DO UPDATE SET
            description = EXCLUDED.description
    """, row)

# Load job skills
skills = pd.read_csv("data/job_skills.csv")
skills = skills.where(pd.notna(skills), None)

for row in skills.itertuples(index=False, name=None):
    cur.execute("""
        INSERT INTO job_skills (job_id, skill)
        VALUES (%s, %s)
        ON CONFLICT (job_id, skill) DO NOTHING
    """, row)

conn.commit()

cur.execute("SELECT COUNT(*) FROM jobs")
print("Total jobs in database:", cur.fetchone()[0])

cur.execute("""
    SELECT COUNT(*)
    FROM jobs
    WHERE description IS NOT NULL
      AND description != ''
""")
print("Jobs with descriptions:", cur.fetchone()[0])

cur.execute("SELECT COUNT(*) FROM job_skills")
print("Total job skills:", cur.fetchone()[0])

cur.close()
conn.close()

print("Data loaded successfully!")
