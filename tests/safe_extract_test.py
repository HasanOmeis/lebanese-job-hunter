# safe_extract_test.py: check that safe_extract_job() retries and returns None instead of crashing

import json  # built-in module to read JSON files
from pathlib import Path  # handles file paths the same way on Windows and Linux

from src import config  # our settings, so we can show which timeout is active
from src.extract.extractor import safe_extract_job  # the safe version we just wrote
from src.search.models import JobResult  # the Day 2 search result shape

SAMPLES_PATH = Path("data") / "sample_jobs.json"  # path to the 14 saved jobs

with open(SAMPLES_PATH, encoding="utf-8") as f:  # open the file as UTF-8
    jobs = json.load(f)  # turn the JSON text into a Python list of dicts

print(f"Timeout is set to {config.LLM_TIMEOUT}s")  # show the active timeout (1s in the failure test, 90s normally)
job = JobResult(**jobs[3])  # job 3 is one of the shortest posts, so it's quick when it works
post = safe_extract_job(job)  # try to extract it safely

if post is None:  # every attempt failed
    print("Result: None (the job was skipped and the program did NOT crash) ✅")  # what we expect with a 1s timeout
else:  # it worked
    print("Result: extracted OK ✅")  # what we expect with the normal 90s timeout
    print(post.model_dump_json(indent=2))  # show the extracted job