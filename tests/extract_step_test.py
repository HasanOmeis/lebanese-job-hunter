# extract_step_test.py: check that extract_for_agent() uses the cache on the second call

import json  # built-in module to read JSON files
from pathlib import Path  # handles file paths the same way on Windows and Linux

from src.extract.extract_step import extract_for_agent  # the function we just wrote

SAMPLES_PATH = Path("data") / "sample_jobs.json"  # the raw jobs from Day 2

with open(SAMPLES_PATH, encoding="utf-8") as f:  # open the raw jobs file
    jobs = json.load(f)[:2]  # take only the first 2 jobs to save quota (2 requests)

print("=== First call (should send 2 jobs to Gemini) ===")  # label for the first run
first = extract_for_agent(jobs)  # extracts both and saves them in the cache

print("\n=== Second call (should use the cache: 0 requests) ===")  # label for the second run
second = extract_for_agent(jobs)  # should find both jobs in the cache

print(f"\nFirst call returned {len(first)} jobs, second call returned {len(second)} jobs")  # both should be 2
print("Same results both times:", first == second)  # should be True: the second call returned the saved copies
for job in second:  # show a short line per job
    print(f"  - {job['title']} | {job['company']} | {len(job['required_skills'])} required skills")  # title, company, skill count