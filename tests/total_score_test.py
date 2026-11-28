"""Check score_job() on the real extracted jobs."""  # file description

import json  # to read the saved jobs file

from src.match.models import UserProfile  # the user profile form
from src.match.total_score import score_job  # the function we're testing

me = UserProfile(  # your profile
    name="Hasan Omeis",  # your name
    target_role="ML Engineer",  # the role you want
    skills=["python", "Pandas", "scikit-learn", "SQL", "Machine Learning", "LangGraph"],  # your skills
    years_experience=3,  # your years of experience
    country="Lebanon",  # your country
    preferred_cities=["Beirut"],  # your on-site city
)  # end of profile

with open("data/extracted_jobs.json", encoding="utf-8") as f:  # open the Day 3 output file
    jobs = json.load(f)  # read it as a list of job dicts

print(f"Scoring {len(jobs)} jobs:\n")  # header line
for i, job in enumerate(jobs):  # go through each job with its number
    result = score_job(me, job)  # score this job
    p = result["parts"]  # short name for the three parts
    print(f"[{i}] {result['total']:>3}  {result['label']:<7}  {job['title']}  ({job['company']})")  # total, label, title
    print(f"     skills {p['skills']:.2f} | location {p['location']:.2f} | experience {p['experience']:.2f}")  # the parts
    for reason in result["reasons"]:  # each reason on its own line
        print(f"     - {reason}")  # print it with a dash