from src.agent.routing import decide_next, finish_node  # decide function + finish node
from src.agent.planner import replan_node         # the replan node
from src.agent.state import make_start_state      # to build a real starting state
from tests.my_profile import MY_PROFILE           # your real profile

state = make_start_state(MY_PROFILE)              # starting state (max_rounds = 2)

cases = [                                         # (need_more_search, round, expected answer)
    (False, 1, "finish"),                         # enough matches after round 1
    (True, 1, "replan"),                          # not enough, 1 of 2 rounds used
    (True, 2, "finish"),                          # not enough, but round limit reached
    (False, 2, "finish"),                         # enough matches at the limit
]
for need, rnd, expected in cases:                 # check every case
    state["need_more_search"], state["round"] = need, rnd  # set the two fields decide_next reads
    got = decide_next(state)                      # ask the decide function
    print(f"need_more={need}, round={rnd} -> {got} {'OK' if got == expected else 'WRONG'}")  # show the answer

state["need_more_search"], state["round"], state["good_count"] = True, 2, 1  # pretend: 2 rounds, only 1 good match
print(finish_node(state)["log"][0])               # expect the "round limit reached" reason

state["round"] = 1                                # back to after round 1
state["used_queries"] = ["machine learning engineer", "python machine learning developer", "ai engineer"]  # round 1 phrases
state["summary"] = "1 good matches out of 6 jobs (Strong 1, Weak 2, Blocked 3). Need more searching."  # a weak round
state["top_jobs"] = [{"title": "AI Engineer"}, {"title": "Senior Machine Learning Engineer"}]  # best titles so far
result = replan_node(state)                       # run the replan node (1 Gemini request)
print(result["log"][0])                           # new phrases, none of them from used_queries