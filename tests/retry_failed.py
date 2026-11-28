# retry_failed.py: extract only the sample jobs missing from data/extracted_jobs.json, then add them to it

import json  # built-in module to read and write JSON files
from pathlib import Path  # handles file paths the same way on Windows and Linux

from src.extract.batch import extract_jobs  # extracts a list of jobs safely
from src.search.models import JobResult  # the Day 2 search result shape

SAMPLES_PATH = Path("data") / "sample_jobs.json"  # the 14 raw jobs from Day 2
OUTPUT_PATH = Path("data") / "extracted_jobs.json"  # the jobs already extracted in Step 7

with open(SAMPLES_PATH, encoding="utf-8") as f:  # open the raw jobs file
    raw_jobs = json.load(f)  # list of raw job dicts

with open(OUTPUT_PATH, encoding="utf-8") as f:  # open the extracted jobs file
    done = json.load(f)  # list of extracted job dicts

done_links = {item["link"] for item in done}  # a set of links already extracted (a set makes "is it in here?" checks fast)
missing = [JobResult(**item) for item in raw_jobs if item["link"] not in done_links]  # raw jobs whose link isn't in the done set

print(f"Already extracted: {len(done)} | Missing: {len(missing)}")  # show what's left to do
if not missing:  # nothing is missing
    print("Nothing to retry ✅")  # all jobs are done
else:  # some jobs are still missing
    extracted, failed = extract_jobs(missing)  # extract only the missing ones
    done.extend(post.model_dump() for post in extracted)  # add the new results to the existing list
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:  # open the output file for writing (replaces the old version)
        json.dump(done, f, indent=2, ensure_ascii=False)  # save the combined list, neat and with special characters kept
    print("\n" + "=" * 80)  # a separator line
    print(f"Added: {len(extracted)} | Still failing: {len(failed)} | Total saved: {len(done)}")  # summary of this run
    if failed:  # some still failed
        print("Run this script again in a minute or two to retry them.")  # how to finish the job