"""Check skill_score() on a hand-made example, then on the real extracted jobs."""  # file description

import json  # to read the saved jobs file

from src.match.models import UserProfile  # the user profile form
from src.match.skill_score import skill_score  # the function we're testing

# ---- Part 1: hand-made example with a known answer ----
example = skill_score(  # score one made-up job
    user_skills=["python", "sql", "pandas"],  # made-up user skills
    required=["python", "sql", "docker", "aws"],  # job requires 4, user has 2
    nice=["pandas", "spark"],  # job would like 2, user has 1
)  # end of call
print("Example:", example)  # show the full result
print("Expected score 0.5 ->", "OK" if example["score"] == 0.5 else "WRONG")  # 0.8*2/4 + 0.2*1/2 = 0.5

# ---- Part 2: the real extracted jobs ----
me = UserProfile(  # your profile
    name="Hasan Omeis",  # your name
    target_role="ML Engineer",  # the role you want
    skills=["python", "Pandas", "scikit-learn", "SQL", "Machine Learning", "LangGraph"],  # your skills
    years_experience=3,  # your years of experience
)  # end of profile

with open("data/extracted_jobs.json", encoding="utf-8") as f:  # open the Day 3 output file
    jobs = json.load(f)  # read it as a list of job dicts

print(f"\nScoring {len(jobs)} jobs:\n")  # header line
for i, job in enumerate(jobs):  # go through each job with its number
    result = skill_score(  # score this job
        me.skills,  # your cleaned skills
        job["required_skills"],  # use your own field name here if it's different
        job["nice_to_have_skills"],  # use your own field name here if it's different
    )  # end of call
    print(f"[{i}] {result['score']:.2f}  {job['title']}  ({job['company']})")  # score, title, company
    print(f"     matched required: {result['matched_required']}")  # what you have
    print(f"     missing required: {result['missing_required']}")  # what you lack
    print(f"     matched nice: {result['matched_nice']}")  # bonus skills you have