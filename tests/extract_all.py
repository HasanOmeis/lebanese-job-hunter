# extract_all.py: extract all saved sample jobs and save the results to data/extracted_jobs.json

import json  # built-in module to read and write JSON files
import time  # built-in module; we use it to measure the total run time
from pathlib import Path  # handles file paths the same way on Windows and Linux

from src.extract.batch import extract_jobs  # extracts a whole list of jobs safely
from src.search.models import JobResult  # the Day 2 search result shape

SAMPLES_PATH = Path("data") / "sample_jobs.json"  # the 14 raw jobs from Day 2
OUTPUT_PATH = Path("data") / "extracted_jobs.json"  # where the extracted jobs will be saved (data/ is not pushed to GitHub)

with open(SAMPLES_PATH, encoding="utf-8") as f:  # open the raw jobs file as UTF-8
    raw_jobs = json.load(f)  # turn the JSON text into a Python list of dicts

jobs = [JobResult(**item) for item in raw_jobs]  # turn every dict into a JobResult

start = time.time()  # note the time before we start
extracted, failed = extract_jobs(jobs)  # extract them all; get back the successes and the failures
minutes = (time.time() - start) / 60  # total run time in minutes

with open(OUTPUT_PATH, "w", encoding="utf-8") as f:  # open the output file for writing ("w" replaces it if it exists)
    json.dump(  # write Python data into the file as JSON
        [post.model_dump() for post in extracted],  # turn every JobPost into a plain dict
        f,  # the file to write into
        indent=2,  # neat indentation so the file is easy to read
        ensure_ascii=False,  # keep characters like é or Arabic letters as they are, not as \u codes
    )  # end of json.dump

print("\n" + "=" * 80)  # a separator line
print(f"Extracted: {len(extracted)}/{len(jobs)} jobs in {minutes:.1f} minutes")  # how many worked, and how long it took
print(f"Saved to: {OUTPUT_PATH}")  # where the results are
if failed:  # at least one job failed
    print(f"Failed ({len(failed)}):")  # how many failed
    for job in failed:  # list each failed job
        print(f"  - {job.source}: {job.title[:70]}")  # its source and title
else:  # nothing failed
    print("Failed: none ✅")  # every job worked