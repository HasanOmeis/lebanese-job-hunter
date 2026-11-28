"""Check location_score() on the real extracted jobs."""  # file description

import json  # to read the saved jobs file

from src.match.location_score import location_score  # the function we're testing
from src.match.models import UserProfile  # the user profile form

me = UserProfile(  # your profile
    name="Hasan Omeis",  # your name
    target_role="ML Engineer",  # the role you want
    skills=["python"],  # skills don't matter for this test
    country="Lebanon",  # your country
    preferred_cities=["Beirut"],  # your on-site city
)  # end of profile

with open("data/extracted_jobs.json", encoding="utf-8") as f:  # open the Day 3 output file
    jobs = json.load(f)  # read it as a list of job dicts

print("work_type values:", sorted({str(j.get("work_type")) for j in jobs}))  # every distinct work_type seen
print("employment_type values:", sorted({str(j.get("employment_type")) for j in jobs}))  # every distinct employment_type seen
print("allowed_regions values:", sorted({str(j.get("allowed_regions")) for j in jobs}))  # every distinct region list seen

print(f"\nScoring {len(jobs)} jobs:\n")  # header line
for i, job in enumerate(jobs):  # go through each job with its number
    result = location_score(me, job)  # score this job
    flag = "BLOCKED" if result["blocked"] else ""  # mark region-locked jobs
    print(f"[{i}] {result['score']:.2f} {flag}  {job['title']}  ({job['company']})")  # score, flag, title, company
    print(f"     {job.get('work_type')} | {job.get('location')} | regions: {job.get('allowed_regions')}")  # raw fields
    print(f"     reasons: {result['reasons']}")  # why it got this score