"""Check rank_for_agent() and save the ranked jobs for Day 6 practice."""  # file description

import json  # to read and write JSON files

from src.match.rank_step import rank_for_agent  # the function we're testing

MY_PROFILE = {  # the profile as a plain dict, like the agent will store it
    "name": "Hasan Omeis",  # your name
    "target_role": "ML Engineer",  # the role you want
    "skills": [  # skills from my CV, only things I used in my 4 projects
        "Python", "pandas", "NumPy", "scikit-learn", "LightGBM", "statsmodels",  # core ML and data
        "Machine Learning", "Feature Engineering", "Time Series", "SHAP",  # ML methods
        "MLflow", "Optuna", "pytest", "FastAPI", "Docker",  # MLOps and deployment
        "LLM", "LangGraph", "LangChain", "AI Agents", "RAG", "ChromaDB", "Embeddings",  # AI engineering
        "Prompt Engineering", "Google Gemini API",  # working with LLMs
        "REST API", "APIs", "Streamlit", "Matplotlib", "Seaborn", "GeoPandas",  # data and apps
        "Git", "GitHub",  # tools
    ],  # end of skill list
    "years_experience": 3,  # freelance since Jan 2023
    "country": "Lebanon",  # your country
    "preferred_cities": ["Beirut"],  # your on-site city
}  # end of profile

with open("data/extracted_jobs.json", encoding="utf-8") as f:  # open the Day 3 output file
    jobs = json.load(f)  # read it as a list of job dicts

result = rank_for_agent(MY_PROFILE, jobs)  # run the agent step with default settings
print("Summary:", result["summary"])  # the one-line summary
print("Good count:", result["good_count"])  # how many jobs scored 50+
print("Need more search:", result["need_more_search"])  # should be False (3 good matches)
print("\nTop jobs:")  # header for the top list
for job in result["top_jobs"]:  # each top job
    print(f"  #{job['rank']} {job['match']['total']} {job['title']} ({job['company']})")  # rank, total, title

strict = rank_for_agent(MY_PROFILE, jobs, min_good=5)  # same jobs, but ask for 5 good matches
print("\nWith min_good=5 ->", strict["summary"])  # should now say "Need more searching."

with open("data/ranked_jobs.json", "w", encoding="utf-8") as f:  # create the practice file for Day 6
    json.dump(result["ranked"], f, ensure_ascii=False, indent=2)  # save all ranked jobs as neat JSON
print("\nSaved", len(result["ranked"]), "ranked jobs to data/ranked_jobs.json")  # confirm the save