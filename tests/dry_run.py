import json                                       # to read the saved sample jobs

from src.agent.graph import build_graph           # builds the agent (with optional fake nodes)
from src.agent.state import make_start_state      # the starting state
from tests.my_profile import MY_PROFILE           # your real profile

with open("data/sample_jobs.json", encoding="utf-8") as f:  # the 14 raw sample jobs from Day 2
    SAMPLES = json.load(f)                        # list of raw job dicts
SAMPLES.sort(key=lambda job: 0 if job["source"] == "jobicy" else 1)  # Jobicy (all blocked) first, to force a weak round 1


def fake_plan(state):                             # fake plan node: fixed phrases, no Gemini
    return {"queries": ["machine learning engineer"], "log": ["Fake plan: ['machine learning engineer']"]}  # phrases + log line


def fake_replan(state):                           # fake replan node: fixed phrases, no Gemini
    return {"queries": ["ai engineer"], "log": ["Fake replan: ['ai engineer']"]}  # phrases + log line


def fake_search(state):                           # fake search node: serves the next batch of sample jobs
    rnd = state["round"] + 1                      # this round's number
    size = state["max_new_jobs"]                  # batch size = the per-round cap (6)
    batch = SAMPLES[(rnd - 1) * size : rnd * size]  # round 1 -> jobs 0-5, round 2 -> jobs 6-11
    return {                                      # same fields the real search node changes
        "new_jobs": batch,                        # jobs waiting for extraction
        "seen_links": state["seen_links"] + [job["link"] for job in batch],  # mark them as seen
        "used_queries": state["used_queries"] + state["queries"],  # remember the phrases
        "round": rnd,                             # update the round counter
        "log": [f"Fake search round {rnd}: {len(batch)} jobs ({sum(j['source'] == 'jobicy' for j in batch)} jobicy)"],  # log line
    }


app = build_graph(plan=fake_plan, search=fake_search, replan=fake_replan)  # agent with fake plan/search/replan
final = app.invoke(make_start_state(MY_PROFILE))  # run the WHOLE loop from start to END; returns the final state

print("=== Step log ===")                         # header
for line in final["log"]:                         # every log line the nodes added, in order
    print(line)                                   # show it
print("\n=== Final state ===")                    # header
print("Rounds:", final["round"], "| Used queries:", final["used_queries"])  # expect 2 rounds, 2 phrases
print("Jobs extracted in total:", len(final["all_extracted"]))  # expect 12 (6 + 6): the reducer joined both rounds
print("Top jobs:", [f"{j['match']['total']} {j['title'][:30]}" for j in final["top_jobs"]])  # the best open jobs