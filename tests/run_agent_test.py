import json                                       # to read the saved file back

from src.agent.run import run_agent, RUN_PATH, LETTER_PATH  # the entry function and where it saves
from tests.my_profile import MY_PROFILE           # your real profile

result = run_agent(MY_PROFILE, max_rounds=1, max_new_jobs=2)  # ONE round, max 2 new jobs: worst case 4 Gemini requests

print("\n=== Result ===")                         # header
print("Summary:", result["summary"])              # the one-line summary
print("Gemini requests:", result["gemini_requests"], "| Rounds:", result["rounds"])  # quota used + rounds
print("Top job:", result["top_jobs"][0]["title"] if result["top_jobs"] else "none")  # the job the letter is for

with open(RUN_PATH, encoding="utf-8") as f:       # open the saved file
    saved = json.load(f)                          # read it back
print("Saved file keys:", list(saved))            # every key that was saved (now includes cover_letter)
print("Saved top jobs:", len(saved["top_jobs"]), "| ranked:", len(saved["ranked"]))  # sizes match the result

letter = saved["cover_letter"]                    # the saved letter dict
print("\n=== Cover letter ===")                   # header
if not letter:                                    # no letter (no top job, or Gemini failed)
    print("No letter this run.")                  # say so
else:                                             # a letter was written
    print("For:", letter["job_title"], "at", letter["company"], "|", letter["words"], "words")  # which job + length
    print("Problems:", letter["problems"] or "none")  # checker results
    print("Markdown file saved:", LETTER_PATH.exists())  # True if data/cover_letter.md was written
    print()                                       # empty line
    print(letter["text"])                         # the ready-to-copy letter