"""Check experience_score() on the real extracted jobs."""  # file description

import json  # to read the saved jobs file

from src.match.experience_score import experience_score  # the function we're testing
from src.match.models import UserProfile  # the user profile form

me = UserProfile(  # your profile
    name="Hasan Omeis",  # your name
    target_role="ML Engineer",  # the role you want
    skills=["python"],  # skills don't matter for this test
    years_experience=3,  # your years of experience
)  # end of profile

with open("data/extracted_jobs.json", encoding="utf-8") as f:  # open the Day 3 output file
    jobs = json.load(f)  # read it as a list of job dicts

print("seniority values:", sorted({str(j.get("seniority")) for j in jobs}))  # every distinct seniority seen
print("min_years values:", sorted({str(j.get("min_years_experience")) for j in jobs}))  # every distinct min years seen

print(f"\nScoring {len(jobs)} jobs:\n")  # header line
for i, job in enumerate(jobs):  # go through each job with its number
    result = experience_score(me, job)  # score this job
    print(f"[{i}] {result['score']:.2f}  needed: {result['years_needed']}  {job['title']}  ({job['company']})")  # score, years, title
    print(f"     seniority: {job.get('seniority')} | min years: {job.get('min_years_experience')}")  # raw fields
    print(f"     reasons: {result['reasons']}")  # why it got this score