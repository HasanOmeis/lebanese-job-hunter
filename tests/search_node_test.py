from src.agent.nodes import search_node           # the node to check
from src.agent.state import make_start_state      # to build a real starting state

profile = {"name": "Hasan", "target_role": "Machine Learning Engineer", "skills": ["python"], "country": "Lebanon"}  # small test profile
state = make_start_state(profile)                 # starting state
state["queries"] = ["machine learning engineer", "ai engineer"]  # fixed phrases (no Gemini needed for this test)

result = search_node(state)                       # round 1: run the search node
for line in result["log"]:                        # print each log line
    print(line)                                   # show it
for job in result["new_jobs"]:                    # print each kept job
    print(f"  [{job['source']}] {job['title'][:60]}")  # source + first 60 characters of the title
print("Round:", result["round"], "| Used queries:", result["used_queries"])  # check the counters

state.update(result)                              # put round 1's changes into the state (like LangGraph would)
state["queries"] = ["machine learning engineer"]  # search the same phrase again
again = search_node(state)                        # round 2
kept_before = {job["link"] for job in result["new_jobs"]}  # links kept in round 1
repeats = [job for job in again["new_jobs"] if job["link"] in kept_before]  # any round-1 jobs that came back?
print(again["log"][0])                            # round 2 summary line
print("Repeats from round 1:", len(repeats))      # should be 0