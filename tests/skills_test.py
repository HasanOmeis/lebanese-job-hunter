# skills_test.py: clean the skills of every extracted job, show what changed, and save the result

import json  # built-in module to read and write JSON files
from pathlib import Path  # handles file paths the same way on Windows and Linux

from src.extract.models import JobPost  # the full job form
from src.extract.skills import clean_job_skills, normalize_skills  # the cleaning functions we just wrote

EXTRACTED_PATH = Path("data") / "extracted_jobs.json"  # the jobs extracted in Step 7

print("Quick check:", normalize_skills(["Sklearn", "LLMs", " python, ", "Python", "SageMaker"]))  # should print ['scikit-learn', 'llm', 'python', 'aws sagemaker']

with open(EXTRACTED_PATH, encoding="utf-8") as f:  # open the extracted jobs file
    posts = [JobPost(**item) for item in json.load(f)]  # turn every saved dict back into a JobPost

all_before = set()  # every distinct skill name before cleaning (a set keeps each name once)
all_after = set()  # every distinct skill name after cleaning
cleaned_posts = []  # the jobs with cleaned skills

for post in posts:  # go through each extracted job
    cleaned = clean_job_skills(post)  # clean its two skill lists
    before = post.required_skills + post.nice_to_have_skills  # all skills before, in one list
    after = cleaned.required_skills + cleaned.nice_to_have_skills  # all skills after, in one list
    all_before.update(before)  # add this job's names to the "before" set
    all_after.update(after)  # add this job's names to the "after" set
    changed = [s for s in before if s not in after]  # names that were renamed or removed as duplicates
    if changed:  # something changed for this job
        print(f"\n{cleaned.title} | {cleaned.company}")  # which job
        print(f"  changed: {changed}")  # the old names that are gone now
    cleaned_posts.append(cleaned)  # keep the cleaned job

print(f"\nDistinct skills: {len(all_before)} -> {len(all_after)}")  # how many different names there were before vs after

with open(EXTRACTED_PATH, "w", encoding="utf-8") as f:  # open the same file for writing (replaces it)
    json.dump([p.model_dump() for p in cleaned_posts], f, indent=2, ensure_ascii=False)  # save the cleaned jobs
print(f"Saved cleaned skills to {EXTRACTED_PATH}")  # confirm where they went