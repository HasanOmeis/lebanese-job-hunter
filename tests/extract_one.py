# extract_one.py: run the extractor on one Exa job and one Jobicy job, and show the results

import json  # built-in module to read JSON files
import time  # built-in module; we use it to measure how long each LLM call takes
from pathlib import Path  # handles file paths the same way on Windows and Linux

from src.extract.extractor import extract_job  # the function we wrote in Step 4
from src.search.models import JobResult  # the Day 2 search result shape

SAMPLES_PATH = Path("data") / "sample_jobs.json"  # path to the 14 saved jobs
TEST_INDEXES = [0, 6]  # job 0 = GulfTalent (Exa), job 6 = Quora (Jobicy)

with open(SAMPLES_PATH, encoding="utf-8") as f:  # open the file as UTF-8
    jobs = json.load(f)  # turn the JSON text into a Python list of dicts

for index in TEST_INDEXES:  # go through the two chosen jobs
    job = JobResult(**jobs[index])  # turn the saved dict into a JobResult (** unpacks the dict into fields)
    print("\n" + "=" * 80)  # a separator line
    print(f"JOB {index} [{job.source}]: {job.title}")  # which job we're extracting
    print("=" * 80)  # another separator line
    start = time.time()  # note the time before the LLM call
    post = extract_job(job)  # send the job to the LLM and get back a JobPost
    seconds = time.time() - start  # how many seconds the call took
    print(post.model_dump_json(indent=2))  # print the filled-in form as neat JSON
    print(f"\nTook {seconds:.1f} seconds")  # show the time with 1 decimal place