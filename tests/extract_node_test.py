import json                                       # to read the saved sample jobs

from src.agent.nodes import extract_node          # the node to check
from src.agent.state import make_start_state      # to build a real starting state

with open("data/sample_jobs.json", encoding="utf-8") as f:  # the 14 sample jobs from Day 2 (all already in the cache)
    samples = json.load(f)                        # turn the JSON text into a list of job dicts

state = make_start_state({"name": "Hasan"})       # starting state (the profile doesn't matter for this node)

state["new_jobs"] = samples[:4]                   # pretend the search node kept the first 4 sample jobs
result = extract_node(state)                      # run the extract node (should use the cache: 0 Gemini requests)
print(result["log"][0])                           # the log line
print("Extracted titles:", [job["title"][:40] for job in result["all_extracted"]])  # short titles of the extracted jobs
print("new_jobs emptied:", result["new_jobs"] == [])  # should be True

state["new_jobs"] = []                            # now pretend a round found nothing
empty = extract_node(state)                       # run the node again
print(empty["log"][0])                            # should say nothing was sent to Gemini
print("Changed fields when empty:", list(empty))  # should be only ['log']