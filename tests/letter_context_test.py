# tests/letter_context_test.py
# Builds the letter context for the top job from the last agent run (no Gemini).

import json  # to read the saved run file
from src.letter.context import build_letter_context, context_to_text  # what we're testing

with open("data/agent_run.json", encoding="utf-8") as f:  # open the last agent run
    run = json.load(f)  # load it as a dict

job = run["top_jobs"][0]  # the best job
profile = run["profile"]  # my profile from the same run
print("Top job:", job["title"], "|", job.get("company"), "|", job["match"]["total"], job["match"]["label"])  # quick look at the job
print("Missing skills (must NOT be in the letter):", job["match"].get("missing_skills", []))  # for comparing later
print()  # empty line

context = build_letter_context(profile, job)  # build the context
print("Chosen projects:", [p["name"] for p in context["projects"]])  # which projects were picked
print()  # empty line
text = context_to_text(context)  # make the fact sheet
print(text)  # show exactly what Gemini will read
print()  # empty line
print("Fact sheet words:", len(text.split()))  # how big it is

fake_job = {"title": "Barista", "company": "Cafe X", "match": {"matched_skills": []}}  # a job with no matched skills
fake = build_letter_context(profile, fake_job)  # should not crash
print("No-match job falls back to:", [p["name"] for p in fake["projects"]])  # expected: ['Lebanon Fire Radar']