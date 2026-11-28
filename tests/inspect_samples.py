import json  # built-in module to read JSON files
from pathlib import Path  # handles file paths the same way on Windows and Linux

SAMPLES_PATH = Path("data") / "sample_jobs.json"  # path to the 14 jobs we saved on Day 2

with open(SAMPLES_PATH, encoding="utf-8") as f:  # open the file as UTF-8 so special characters read correctly
    jobs = json.load(f)  # turn the JSON text into a Python list of dicts

print(f"Total jobs: {len(jobs)}\n")  # show how many jobs were loaded

for i, job in enumerate(jobs):  # loop over every job, with its number i
    text_length = len(job["text"])  # count how many characters the job text has
    print(f"[{i}] {job['source']:<8} | {text_length:>6} chars | {job['title'][:60]}")  # one line per job: number, source, length, short title

lengths = [len(job["text"]) for job in jobs]  # list of all text lengths
print(f"\nShortest: {min(lengths)} chars")  # the smallest text length
print(f"Longest:  {max(lengths)} chars")  # the biggest text length
print(f"Average:  {sum(lengths) // len(lengths)} chars")  # the average length, as a whole number

exa_job = next(job for job in jobs if job["source"] != "jobicy")  # find the first job that didn't come from Jobicy (an Exa job)
jobicy_job = next(job for job in jobs if job["source"] == "jobicy")  # find the first Jobicy job

for label, job in [("EXA JOB", exa_job), ("JOBICY JOB", jobicy_job)]:  # go through the two example jobs
    print("\n" + "=" * 80)  # a separator line so the output is easy to read
    print(f"{label}: {job['title']}")  # print which job this is
    print(f"Link: {job['link']}")  # print its link
    print("=" * 80)  # another separator line
    print(job["text"][:2000])  # print the first 2000 characters of its text