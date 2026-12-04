import operator                                   # gives operator.add, used to join lists in reducers
from typing import Annotated, TypedDict           # TypedDict = a dict with named, typed keys; Annotated = attach a reducer to a type

MAX_ROUNDS = 2                                    # quota guard: at most 2 search rounds per run
MAX_NEW_JOBS_PER_ROUND = 6                        # quota guard: at most 6 new jobs sent to Gemini per round


class AgentState(TypedDict):                      # the shared "notebook" every node reads and writes
    profile: dict                                 # the user's profile (same dict format rank_for_agent uses)
    queries: list[str]                            # search phrases for the current round
    used_queries: list[str]                       # all search phrases already tried (so replan doesn't repeat them)
    round: int                                    # how many search rounds have run so far
    max_rounds: int                               # the round limit for this run
    max_new_jobs: int                             # the new-jobs-per-round limit for this run
    seen_links: list[str]                         # links of every job already found (to skip duplicates)
    new_jobs: list[dict]                          # raw jobs found in this round only (waiting for extraction)
    all_extracted: Annotated[list[dict], operator.add]  # every extracted job so far; new ones are ADDED, not replaced
    ranked: list[dict]                            # all extracted jobs after ranking
    top_jobs: list[dict]                          # the best non-blocked jobs
    good_count: int                               # how many jobs scored Good or Strong
    need_more_search: bool                        # True when there are too few good matches
    summary: str                                  # one-line summary from the rank step
    cover_letter: dict                            # the letter for the top job ({} when there is none)
    log: Annotated[list[str], operator.add]       # step-by-step log; each node ADDS its lines


def make_start_state(profile: dict, max_rounds: int = MAX_ROUNDS, max_new_jobs: int = MAX_NEW_JOBS_PER_ROUND) -> AgentState:  # build the empty starting state
    return {                                      # return a dict with every field filled in
        "profile": profile,                       # the user's profile
        "queries": [],                            # no search phrases yet (the plan node fills these)
        "used_queries": [],                       # nothing tried yet
        "round": 0,                               # no rounds run yet
        "max_rounds": max_rounds,                 # round limit for this run
        "max_new_jobs": max_new_jobs,             # new-jobs-per-round limit for this run
        "seen_links": [],                         # no jobs seen yet
        "new_jobs": [],                           # nothing waiting for extraction
        "all_extracted": [],                      # no extracted jobs yet
        "ranked": [],                             # nothing ranked yet
        "top_jobs": [],                           # no top jobs yet
        "good_count": 0,                          # no good matches yet
        "need_more_search": True,                 # at the start we obviously need to search
        "summary": "",                            # no summary yet
        "cover_letter": {},                       # no letter yet (the letter node fills it at the end)
        "log": ["Agent started."],                # first line of the step log
    }