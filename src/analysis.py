
import pandas as pd

# Load dataset
df = pd.read_csv("data/jobs_clean.csv")

print("TOTAL JOBS:", len(df))

print("\nJOB CATEGORY DISTRIBUTION:")
print(df["role_category"].value_counts())

print("\nTOP 10 COMPANIES:")
print(df["company"].value_counts().head(10))

print("\nTOP 10 JOB LOCATIONS:")
print(df["city_searched"].value_counts().head(10))

print("\nMISSING VALUES:")
print(df.isnull().sum())

print("\nDATA ANALYSIS COMPLETED!")
