
import os
import pandas as pd
from sqlalchemy import create_engine
from dotenv import load_dotenv
from urllib.parse import quote_plus

load_dotenv()

DB_USER = quote_plus(os.getenv("DB_USER"))
DB_PASS = quote_plus(os.getenv("DB_PASS"))
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")

DATABASE_URL = (
    f"postgresql+psycopg2://{DB_USER}:{DB_PASS}"
    f"@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

engine = create_engine(DATABASE_URL)

os.makedirs("data", exist_ok=True)

jobs = pd.read_sql("SELECT * FROM jobs", engine)
skills = pd.read_sql("SELECT * FROM job_skills", engine)

jobs_export = jobs.drop(columns=["description"], errors="ignore")
jobs_export.to_csv("data/jobs.csv", index=False)
skills.to_csv("data/job_skills.csv", index=False)

engine.dispose()

print("Export completed successfully!")
print("Total jobs:", len(jobs))
print("Total job skills:", len(skills))
