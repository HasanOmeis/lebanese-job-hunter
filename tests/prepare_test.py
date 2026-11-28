# prepare_test.py: check prepare_text() on all saved sample jobs

import json  # built-in module to read JSON files
from pathlib import Path  # handles file paths the same way on Windows and Linux

from src.extract.prepare import prepare_text  # the function we just wrote

SAMPLES_PATH = Path("data") / "sample_jobs.json"  # path to the 14 saved jobs

with open(SAMPLES_PATH, encoding="utf-8") as f:  # open the file as UTF-8
    jobs = json.load(f)  # turn the JSON text into a Python list of dicts

total_before = 0  # running total of characters before cleaning
total_after = 0  # running total of characters after cleaning

for i, job in enumerate(jobs):  # loop over every job, with its number i
    before = len(job["text"])  # length of the raw text
    after = len(prepare_text(job["text"]))  # length after prepare_text()
    total_before += before  # add to the "before" total
    total_after += after  # add to the "after" total
    print(f"[{i}] {job['source']:<8} | {before:>5} -> {after:>5} chars")  # one line per job: before -> after

saved = 100 * (total_before - total_after) / total_before  # percentage of characters removed
print(f"\nTotal: {total_before} -> {total_after} chars ({saved:.1f}% smaller)")  # overall result, 1 decimal place

print("\n" + "=" * 80)  # a separator line
print("FIRST 800 CHARS OF JOB 0 AFTER CLEANING:")  # label for the preview below
print("=" * 80)  # another separator line
print(prepare_text(jobs[0]["text"])[:800])  # show the start of the cleaned GulfTalent job