import json                                       # to read the Day 3 extracted jobs

from src.agent.nodes import rank_node             # the node to check
from src.agent.state import make_start_state      # to build a real starting state
from tests.my_profile import MY_PROFILE           # your real profile

with open("data/extracted_jobs.json", encoding="utf-8") as f:  # the 14 jobs extracted on Day 3
    jobs = json.load(f)                           # list of extracted job dicts

state = make_start_state(MY_PROFILE)              # starting state with your profile
state["all_extracted"] = jobs                     # pretend these were extracted by the agent
result = rank_node(state)                         # run the rank node (0 Gemini requests)
for line in result["log"]:                        # print each log line
    print(line)                                   # show it
print("need_more_search:", result["need_more_search"], "| top_jobs:", len(result["top_jobs"]))  # expect False | 5

state["all_extracted"] = []                       # now pretend nothing was extracted
empty = rank_node(state)                          # run the node on an empty list
print("Empty:", empty["summary"], "| need_more_search:", empty["need_more_search"])  # should not crash; expect True