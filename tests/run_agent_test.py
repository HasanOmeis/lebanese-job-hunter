import json                                       # to read the saved file back

from src.agent.run import run_agent, RUN_PATH     # the entry function and where it saves
from tests.my_profile import MY_PROFILE           # your real profile

result = run_agent(MY_PROFILE, max_rounds=1)      # ONE round only, to keep quota use small (live log is printed)

print("\n=== Result ===")                         # header
print("Summary:", result["summary"])              # the one-line summary
print("Gemini requests:", result["gemini_requests"], "| Rounds:", result["rounds"])  # quota used + rounds
print("Top job:", result["top_jobs"][0]["title"] if result["top_jobs"] else "none")  # what Day 6 will write a letter for

with open(RUN_PATH, encoding="utf-8") as f:       # open the saved file
    saved = json.load(f)                          # read it back
print("Saved file keys:", list(saved))            # every key that was saved
print("Saved top jobs:", len(saved["top_jobs"]), "| ranked:", len(saved["ranked"]))  # sizes match the result