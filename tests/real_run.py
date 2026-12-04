import re                                         # regular expressions: to find numbers inside log lines
import time                                       # to measure how long the run takes

from src.agent.graph import build_graph           # the real agent (no fakes passed)
from src.agent.state import make_start_state      # the starting state
from tests.my_profile import MY_PROFILE           # your real profile

app = build_graph()                               # real plan, search, extract, rank, replan, finish
start = make_start_state(MY_PROFILE)              # max 2 rounds, max 6 new jobs per round
t0 = time.time()                                  # start the clock

printed = 0                                       # how many log lines we've already printed
final = start                                     # will hold the last state snapshot
for snapshot in app.stream(start, stream_mode="values"):  # get the full state after every node, live
    for line in snapshot["log"][printed:]:        # only the log lines added since the last snapshot
        print(line)                               # show them right away
    printed = len(snapshot["log"])                # remember how many we've printed
    final = snapshot                              # keep the latest state (the last one is the final state)

minutes = (time.time() - t0) / 60                 # how long the run took, in minutes
sent = sum(int(n) for n in re.findall(r"(\d+) sent to Gemini", "\n".join(final["log"])))  # extraction requests from the extract log lines
plans = sum(1 for line in final["log"] if line.startswith(("Plan (Gemini)", "Replan (Gemini)")))  # plan/replan requests that used Gemini

print("\n=== Run summary ===")                    # header
print(f"Time: {minutes:.1f} min | Rounds: {final['round']} | Jobs extracted: {len(final['all_extracted'])}")  # basic numbers
print(f"Gemini requests this run: {sent + plans} ({plans} plan/replan + {sent} extraction)")  # quota used by this run
print("Top jobs:")                                # header for the top list
for job in final["top_jobs"]:                     # the best open jobs
    m = job["match"]                              # score details
    print(f"  #{job['rank']} {m['total']} {m['label']} | {job['title']} | {job.get('company', '?')} | {job.get('location', '?')}")  # one line per job