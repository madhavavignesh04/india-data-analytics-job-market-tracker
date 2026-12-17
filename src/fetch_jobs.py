
import os
import requests
import pandas as pd
from dotenv import load_dotenv
from config import ROLES_TO_SEARCH, CITIES, ROLE_RULES

# Load API credentials
load_dotenv()

APP_ID = os.getenv("ADZUNA_ID")
APP_KEY = os.getenv("ADZUNA_KEY")

if not APP_ID or not APP_KEY:
    raise ValueError("Adzuna API credentials missing in .env file")


# Maximum API calls for this test
MAX_API_CALLS = 1
api_calls = 0

# Classify job roles
def classify_role(title):
    t = (title or "").lower()

    for role, keywords in ROLE_RULES:
        if any(k in t for k in keywords):
            return role

    return "Other"


rows = []

# Use first 4 roles and all 5 cities
selected_roles = ["data analyst"]

for role in selected_roles:
    for city in ["Mumbai"]:

        if api_calls >= MAX_API_CALLS:
            break

        page = 1

        url = f"https://api.adzuna.com/v1/api/jobs/in/search/{page}"

        params = {
            "app_id": APP_ID,
            "app_key": APP_KEY,
            "results_per_page": 50,
            "what": role,
            "where": city
        }

        try:
            print(f"\nSearching: {role} | {city}")

            response = requests.get(
                url,
                params=params,
                timeout=30
            )

            api_calls += 1

            print("Status Code:", response.status_code)

            response.raise_for_status()

            results = response.json().get("results", [])

            for job in results:
                rows.append({
                    "job_id": job.get("id"),
                    "title": job.get("title"),
                    "role_category": classify_role(job.get("title")),
                    "role_searched": role,
                    "company": (job.get("company") or {}).get("display_name"),
                    "location": (job.get("location") or {}).get("display_name"),
                    "city_searched": city,
                    "salary_min": job.get("salary_min"),
                    "salary_max": job.get("salary_max"),
                    "salary_is_predicted": job.get("salary_is_predicted"),
                    "description": job.get("description"),
                    "posted_date": job.get("created"),
                    "url": job.get("redirect_url")
                })

            print("Jobs received:", len(results))

        except requests.RequestException as error:
            print("API Error:", error)

    if api_calls >= MAX_API_CALLS:
        break


# Save data and preserve existing records
os.makedirs("data", exist_ok=True)

new_df = pd.DataFrame(rows)

file_path = "data/raw_jobs.csv"

if os.path.exists(file_path):
    old_df = pd.read_csv(file_path)
    df = pd.concat([old_df, new_df], ignore_index=True)
else:
    df = new_df

if not df.empty:
    df = df.drop_duplicates(subset=["job_id"])
    df = df[df["role_category"] != "Other"]

    df.to_csv(file_path, index=False)

    print("\nTotal unique relevant jobs:", len(df))
else:
    print("No jobs returned. Check API response.")

print("\nAPI calls used in this run:", api_calls)
print("Job data collection completed!")
