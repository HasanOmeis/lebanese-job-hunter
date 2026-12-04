from src.search.job_search_tool import job_search  # the Day 2 LangChain tool (Exa boards + Jobicy)
from src.search.search_jobs import normalize_link  # the Day 2 helper that turns a link into one simple form
from src.extract.extract_step import extract_for_agent, load_cache  # Day 3: cached extraction + reading the cache
from src.match.rank_step import rank_for_agent    # Day 4: scores and ranks jobs, sets need_more_search

PER_SOURCE = 5                                    # results asked from each source per phrase (keeps Exa/Jobicy calls small)
SOURCE_ORDER = {"exa": 0, "jobicy": 1}            # Exa jobs first (Lebanese/Gulf boards), Jobicy after (mostly region-locked)
LOG_TOP = 3                                       # how many top jobs to show in the log after ranking


def search_node(state: dict) -> dict:             # the LangGraph node: search every phrase of this round
    profile = state["profile"]                    # read the profile from the state
    location = profile.get("country") or "Lebanon"  # location for the local boards; "Lebanon" if the profile has none
    seen = set(state["seen_links"])               # links from earlier rounds, as a set for fast checking
    round_seen = set()                            # links found in THIS round (so two phrases don't add the same job twice)
    found = []                                    # new jobs found this round, before the cap
    lines = []                                    # log lines for each phrase

    for query in state["queries"]:                # go through each search phrase
        jobs = job_search.invoke({"role": query, "location": location, "max_per_source": PER_SOURCE})  # run the tool
        fresh = 0                                 # how many new jobs this phrase gave
        for job in jobs:                          # go through each result
            key = normalize_link(job["link"])     # simple form of the link
            if key in seen or key in round_seen:  # already seen in an earlier round or earlier in this round
                continue                          # skip it
            round_seen.add(key)                   # remember it for the rest of this round
            found.append(job)                     # keep it as a candidate
            fresh += 1                            # count it
        lines.append(f"  '{query}': {len(jobs)} results, {fresh} new")  # one log line per phrase

    found.sort(key=lambda job: SOURCE_ORDER.get(job["source"], 9))  # Exa first, Jobicy after (order inside each source stays the same)
    kept = found[: state["max_new_jobs"]]         # quota guard: keep only the first few
    skipped = len(found) - len(kept)              # how many were cut by the cap
    new_seen = state["seen_links"] + [normalize_link(job["link"]) for job in kept]  # mark ONLY kept jobs as seen

    round_number = state["round"] + 1             # this is the next round
    header = f"Search round {round_number} ({location}): {len(found)} new jobs, kept {len(kept)}, skipped {skipped} (cap {state['max_new_jobs']})"  # summary line
    return {                                      # only the fields this node changes
        "new_jobs": kept,                         # the jobs waiting for extraction
        "seen_links": new_seen,                   # updated list of seen links
        "used_queries": state["used_queries"] + state["queries"],  # remember the phrases we just tried
        "round": round_number,                    # update the round counter
        "log": [header] + lines,                  # summary line + one line per phrase (ADDED to the log)
    }


def extract_node(state: dict) -> dict:            # the LangGraph node: extract details from this round's new jobs
    jobs = state["new_jobs"]                      # the jobs the search node kept this round
    if not jobs:                                  # nothing new was found this round
        return {"log": ["Extract: no new jobs this round, nothing sent to Gemini."]}  # just note it; no other changes

    cache = load_cache()                          # the extractions we already have (keyed by link)
    cached = sum(1 for job in jobs if job["link"] in cache)  # how many are already extracted (free)
    to_send = len(jobs) - cached                  # how many will cost a Gemini request each

    extracted = extract_for_agent(jobs)           # extract them (cached ones are reused, new ones go to Gemini)
    failed = len(jobs) - len(extracted)           # jobs that failed after all retries (left out)

    line = f"Extract: {len(extracted)}/{len(jobs)} jobs extracted ({cached} from cache, {to_send} sent to Gemini, {failed} failed)"  # log line
    return {                                      # only the fields this node changes
        "all_extracted": extracted,               # ADDED to the jobs from earlier rounds (reducer)
        "new_jobs": [],                           # this round's jobs are done
        "log": [line],                            # one log line (ADDED to the log)
    }


def rank_node(state: dict) -> dict:               # the LangGraph node: score and rank every job found so far
    result = rank_for_agent(state["profile"], state["all_extracted"])  # Day 4 ranking on ALL rounds' jobs (no Gemini)
    lines = [f"Rank: {result['summary']}"]        # first log line: the one-line summary
    for job in result["top_jobs"][:LOG_TOP]:      # the best few open jobs
        match = job["match"]                      # the score details added by Day 4
        lines.append(f"  #{job['rank']} {match['total']} {match['label']} | {job['title']} | {job.get('company', '?')}")  # rank, score, label, title, company
    return {                                      # only the fields this node changes
        "ranked": result["ranked"],               # all jobs, best first
        "top_jobs": result["top_jobs"],           # the best open jobs
        "good_count": result["good_count"],       # how many scored Good or Strong
        "need_more_search": result["need_more_search"],  # True if fewer than 3 good matches
        "summary": result["summary"],             # the one-line summary
        "log": lines,                             # summary + top jobs (ADDED to the log)
    }