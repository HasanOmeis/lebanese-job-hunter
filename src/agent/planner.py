from pydantic import BaseModel, Field             # BaseModel = a form with typed fields; Field = add a description for the LLM
from langchain_core.messages import SystemMessage, HumanMessage  # message types: rules for the model + the actual request

from src.llm import get_llm                       # our Day 1 helper that returns the Gemini chat model

MAX_QUERIES = 3                                   # at most 3 search phrases per round (keeps searches and quota small)
FALLBACK_ROLES = ["machine learning engineer", "ai engineer", "data scientist"]  # used if Gemini fails
NOTE_TOP = 5                                      # how many top job titles to show Gemini when replanning


class SearchPlan(BaseModel):                      # the form Gemini must fill in
    queries: list[str] = Field(description="2 or 3 short job-title search phrases, 2 to 5 words each")  # the phrases to search
    reason: str = Field(description="One short sentence explaining why these phrases were chosen")      # why, for the step log


SYSTEM_RULES = """You plan job searches for a job-hunting agent.
Return 2 or 3 short job-title phrases to type into job boards (Lebanese, Gulf and remote boards).
Rules:
1. Each phrase is a job title of 2 to 5 words, in English, lowercase.
2. Base them on the target role and the person's skills.
3. No locations, no company names, no words like AND/OR, no quotes.
4. Do not repeat any phrase from the "already tried" list; pick different titles instead.
5. Prefer titles that fit the person's experience level."""  # the rules sent as the system message


def clean_queries(raw: list[str], used: list[str], limit: int = MAX_QUERIES) -> list[str]:  # tidy a list of phrases
    used_lower = {u.strip().lower() for u in used}  # phrases already tried, lowercased, as a set for fast checking
    cleaned = []                                  # the tidy phrases we will return
    for q in raw:                                 # go through each phrase
        q = " ".join(q.strip().lower().split())   # trim, lowercase, and squeeze multiple spaces into one
        if not q:                                 # skip empty phrases
            continue                              # go to the next phrase
        if q in used_lower or q in cleaned:       # skip phrases already tried or already in our list
            continue                              # go to the next phrase
        cleaned.append(q)                         # keep this phrase
        if len(cleaned) >= limit:                 # stop once we have enough
            break                                 # leave the loop
    return cleaned                                # give back the tidy list


def fallback_queries(profile: dict, used: list[str]) -> list[str]:  # fixed phrases for when Gemini fails
    target = profile.get("target_role", "")       # the user's target role (may be empty)
    return clean_queries([target] + FALLBACK_ROLES, used)  # target role first, then the fixed list, minus anything tried


def ask_for_queries(profile: dict, used: list[str], found_note: str = "") -> tuple[list[str], str]:  # ask Gemini for phrases
    llm = get_llm()                               # get the Gemini chat model
    planner = llm.with_structured_output(SearchPlan)  # make it answer by filling the SearchPlan form
    skills = ", ".join(profile.get("skills", [])[:20])  # first 20 skills as one string (keeps the prompt short)
    request = (                                   # build the human message text
        f"Target role: {profile.get('target_role', '')}\n"   # the role they want
        f"Years of experience: {profile.get('years_experience', 0)}\n"  # their experience
        f"Skills: {skills}\n"                     # their skills
        f"Already tried: {', '.join(used) if used else 'none'}\n"  # phrases not to repeat
        f"{found_note}"                           # optional note from replan about what was found so far
    )
    plan = planner.invoke([SystemMessage(content=SYSTEM_RULES), HumanMessage(content=request)])  # 1 Gemini request
    return clean_queries(plan.queries, used), plan.reason  # tidy phrases + the reason


def get_queries(profile: dict, used: list[str], found_note: str = "") -> tuple[list[str], str, str]:  # Gemini first, fallback if needed
    try:                                          # Gemini can fail (quota, timeout, bad answer)
        queries, reason = ask_for_queries(profile, used, found_note)  # ask Gemini for phrases
        source = "Gemini"                         # remember where the phrases came from
    except Exception as e:                        # any error from Gemini
        queries, reason = [], f"Gemini failed ({type(e).__name__})"  # no phrases, note the error type
        source = "fallback"                       # we will use the fixed phrases
    if not queries:                               # Gemini failed or gave nothing usable
        queries = fallback_queries(profile, used)  # use the fixed phrases instead
        source = "fallback"                       # note it
    return queries, source, reason                # phrases, where they came from, and why


def plan_node(state: dict) -> dict:               # the LangGraph node: first search plan
    queries, source, reason = get_queries(state["profile"], state["used_queries"])  # no note: nothing found yet
    return {                                      # only the fields this node changes
        "queries": queries,                       # the phrases for the first search round
        "log": [f"Plan ({source}): {queries} | {reason}"],  # one log line (ADDED to the log)
    }


def replan_node(state: dict) -> dict:             # the LangGraph node: new search phrases after a weak round
    titles = [job["title"] for job in state["top_jobs"][:NOTE_TOP]]  # titles of the best jobs found so far
    note = (                                      # tell Gemini what happened so it can change direction
        f"Results so far: {state['summary']}\n"   # e.g. "1 good matches out of 6 jobs ... Need more searching."
        f"Best titles found: {', '.join(titles) if titles else 'none'}\n"  # what the good jobs were called
        "Suggest DIFFERENT job titles that could find more jobs open to someone based in Lebanon."  # the ask
    )
    queries, source, reason = get_queries(state["profile"], state["used_queries"], note)  # Gemini first, fallback if needed
    line = f"Replan ({source}): {queries} | {reason}" if queries else "Replan: no new phrases left to try"  # log line
    return {                                      # only the fields this node changes
        "queries": queries,                       # the phrases for the next search round (may be empty)
        "log": [line],                            # one log line (ADDED to the log)
    }