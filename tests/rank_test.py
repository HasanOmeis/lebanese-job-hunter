"""Rank the real extracted jobs and check the order makes sense."""  # file description

import json  # to read the saved jobs file
from collections import Counter  # counts how many times each value appears

from src.match.models import UserProfile  # the user profile form
from src.match.rank import rank_jobs  # the function we're testing

TOP_N = 5  # how many top jobs to show in detail

MY_SKILLS = [  # skills from my CV, only things I used in my 4 projects
    "Python", "pandas", "NumPy", "scikit-learn", "LightGBM", "statsmodels",  # core ML and data
    "Machine Learning", "Feature Engineering", "Time Series", "SHAP",  # ML methods
    "MLflow", "Optuna", "pytest", "FastAPI", "Docker",  # MLOps and deployment
    "LLM", "LangGraph", "LangChain", "AI Agents", "RAG", "ChromaDB", "Embeddings",  # AI engineering
    "Prompt Engineering", "Google Gemini API",  # working with LLMs
    "REST API", "APIs", "Streamlit", "Matplotlib", "Seaborn", "GeoPandas",  # data and apps
    "Git", "GitHub",  # tools
]  # end of skill list

me = UserProfile(  # your profile
    name="Hasan Omeis",  # your name
    target_role="ML Engineer",  # the role you want
    skills=MY_SKILLS,  # your real skills (cleaned by normalize_skills automatically)
    years_experience=3,  # freelance since Jan 2023
    country="Lebanon",  # your country
    preferred_cities=["Beirut"],  # your on-site city
)  # end of profile

print(f"Profile has {len(me.skills)} skills after cleaning\n")  # check how many survived normalize_skills

with open("data/extracted_jobs.json", encoding="utf-8") as f:  # open the Day 3 output file
    jobs = json.load(f)  # read it as a list of job dicts

ranked = rank_jobs(me, jobs)  # score and sort all jobs

print(f"===== TOP {TOP_N} =====\n")  # header for the detailed part
for item in ranked[:TOP_N]:  # only the first few jobs
    m = item["match"]  # short name for the match result
    print(f"#{item['rank']}  {m['total']}  {m['label']}  {item['title']}  ({item['company']})")  # rank, total, label, title
    print(f"    {item.get('link')}")  # the job link, so you can open it
    for reason in m["reasons"]:  # each reason on its own line
        print(f"    - {reason}")  # print it with a dash
    print()  # empty line between jobs

print("===== FULL RANKING =====\n")  # header for the short table
for item in ranked:  # every job
    m = item["match"]  # short name for the match result
    print(f"#{item['rank']:<3} {m['total']:>3}  {m['label']:<7}  skills {m['parts']['skills']:.2f}  {item['title']}")  # one line per job

counts = Counter(item["match"]["label"] for item in ranked)  # e.g. {"Weak": 5, "Blocked": 8, "Good": 1}
print("\nLabel counts:", dict(counts))  # show the counts