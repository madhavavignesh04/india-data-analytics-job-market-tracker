India Data & Analytics Job Market Tracker

An interactive job market intelligence dashboard that analyses Data & Analytics job postings across five major Indian cities.

Live Dashboard: https://india-data-analytics-job-market-tracker.streamlit.app/

GitHub Repository: https://github.com/madhavavignesh04/india-data-analytics-job-market-tracker

Dashboard Preview

1. Market Overview

   ![Market Overview](screenshots/01-overview.png)

2. Skills Intelligence
   
   ![Market Overview](screenshots/01-overview.png)

3. Job Explorer
 
   ![Job Explorer](screenshots/03-job-explorer.png)

4. Compare & Insights

   ![Job Explorer](screenshots/03-job-explorer.png)

5. Role vs Skill Heatmap

   ![Role vs Skill Heatmap](screenshots/05-role-skill-heatmap.png)

Project Overview

The India Data & Analytics Job Market Tracker helps users explore hiring demand, identify in-demand technical skills, compare job opportunities across cities, and understand analytics industry trends.

The project uses job posting data collected through the Adzuna API and presents insights through an interactive Streamlit dashboard.

Problem Statement

Job seekers often find it difficult to understand:

* Which analytics skills are in demand?
* Which cities have more job opportunities?
* Which companies are hiring?
* What salary information is available?
* Which skills should they focus on learning?

This project aims to make job market insights easier to explore using data analytics.

Technologies Used

* Python
* Pandas
* SQL
* PostgreSQL
* Streamlit
* Plotly
* Adzuna API

Project Features

* Job demand analysis across five Indian cities.
* Role-wise job posting analysis.
* Identification of in-demand technical skills.
* Interactive job explorer with filters.
* Salary information analysis.
* Role vs Skill heatmap.
* City-wise hiring comparison.
* Interactive dashboard visualizations.

Dataset Overview

Metric	Value
Total Job Postings	248
Hiring Companies	178
Cities Covered	5
Skills Identified	29
Jobs with Skills Detected	33.1%
Salary Information Available	19.0%

Key Insights

* SQL was the most frequently detected skill.
* Python and Excel were also among the frequently detected skills.
* Power BI appeared as an important business intelligence skill.
* Data Analyst postings dominated the collected sample.
* Salary information was available only for a subset of job postings.

Project Workflow

1. Collect job posting data using the Adzuna API.
2. Process and clean the collected data using Python and Pandas.
3. Extract technical skills from job descriptions.
4. Store and analyse structured data using PostgreSQL and SQL.
5. Export processed datasets into CSV files.
6. Build an interactive dashboard using Streamlit and Plotly.
7. Deploy the dashboard using Streamlit Community Cloud.

Project Structure

india-data-analytics-job-market-tracker/
│
├── app.py
├── export_data.py
├── requirements.txt
├── .gitignore
│
├── data/
│   ├── jobs.csv
│   └── job_skills.csv
│
└── src/
    ├── analysis.py
    ├── config.py
    ├── extract_skills.py
    ├── fetch_jobs.py
    ├── job_analyzer.py
    ├── load_postgres.py
    └── test_connection.py

Run Locally

1. Clone the repository

git clone https://github.com/madhavavignesh04/india-data-analytics-job-market-tracker.git

2. Navigate to the project folder

cd india-data-analytics-job-market-tracker

3. Install dependencies

pip install -r requirements.txt

4. Run the dashboard

streamlit run app.py

Data Limitations

* The dashboard uses a collected Adzuna API sample, not every job available in India.
* Data Analyst postings dominate the collected sample.
* Job descriptions may be truncated, affecting skill detection.
* Skill percentages are indicative lower-bound estimates.
* Salary information is available only for a subset of postings.
* Job postings may expire or become unavailable.

Data Source & Attribution

Job market data is sourced using the Adzuna API.

This project is an independent educational and portfolio project.

Author

Madhava Vignesh S

BE Computer Science and Engineering Graduate

GitHub Profile: github.com/madhavavignesh04
