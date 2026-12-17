
ROLES_TO_SEARCH = [
    "data analyst",

    "business analyst",

    "bi analyst",

    "data scientist",

    "data engineer",

    "power bi developer",

    "junior data analyst",

    "analytics intern",

    "sql developer",

    "reporting analyst",

    "mis analyst",

    "data analytics",
]

CITIES = [
    "Chennai",
    "Bangalore",
    "Hyderabad",
    "Pune",
    "Mumbai"
]

PAGES_PER_SEARCH = 5

ROLE_RULES = [
    ("Data Engineer", ["data engineer", "etl", "big data"]),
    ("Data Scientist", ["data scientist", "machine learning", "ml engineer", "ai engineer"]),
    ("BI / Power BI", ["power bi", "powerbi", "bi analyst", "bi developer", "tableau", "business intelligence"]),
    ("Business Analyst", ["business analyst"]),
    ("Data Analyst", ["data analyst", "analytics", "analyst"]),
]


SKILLS = {
    "SQL": r"\bsql\b",
    "MySQL": r"\bmysql\b",
    "PostgreSQL": r"\bpostgresql\b|\bpostgres\b",
    "SQL Server": r"\bsql server\b",
    "Python": r"\bpython\b",
    "R": r"\br programming\b|\blanguage r\b",
    "Excel": r"\bexcel\b",
    "Advanced Excel": r"\badvanced excel\b",
    "VLOOKUP": r"\bvlookup\b",
    "Power Query": r"\bpower query\b",
    "Power BI": r"\bpower\s?bi\b",
    "DAX": r"\bdax\b",
    "Tableau": r"\btableau\b",
    "Looker": r"\blooker\b",
    "Pandas": r"\bpandas\b",
    "NumPy": r"\bnumpy\b",
    "Matplotlib": r"\bmatplotlib\b",
    "Seaborn": r"\bseaborn\b",
    "Statistics": r"\bstatistics?\b",
    "Machine Learning": r"\bmachine learning\b",
    "Deep Learning": r"\bdeep learning\b",
    "AWS": r"\baws\b",
    "Azure": r"\bazure\b",
    "GCP": r"\bgcp\b|google cloud",
    "Snowflake": r"\bsnowflake\b",
    "Spark": r"\bspark\b",
    "Airflow": r"\bairflow\b",
    "ETL": r"\betl\b",
    "Git": r"\bgit\b",
    "Data Cleaning": r"\bdata cleaning\b",
    "Data Visualization": r"\bdata visualization\b",
    "Data Warehousing": r"\bdata warehousing\b",
}
