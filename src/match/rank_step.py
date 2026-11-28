"""The ranking step the Day 5 agent calls: dicts in, dicts out."""  # file description

from collections import Counter  # counts how many jobs got each label

from src.match.models import UserProfile  # the user profile form
from src.match.rank import rank_jobs  # scores and sorts jobs
from src.match.total_score import GOOD_MATCH  # 50: the line between Weak and Good

TOP_N = 5  # how many top jobs to hand back
MIN_GOOD_MATCHES = 3  # fewer good matches than this means "search again"


def rank_for_agent(  # rank jobs in a form the agent can store in its state
    profile_data: dict,  # the user profile as a plain dict
    jobs: list[dict],  # extracted job dicts from extract_for_agent()
    top_n: int = TOP_N,  # how many top jobs to return
    min_good: int = MIN_GOOD_MATCHES,  # how many good matches we want before stopping
) -> dict:  # a plain dict with everything the agent needs
    profile = UserProfile(**profile_data)  # ** unpacks the dict into named fields; skills get cleaned here
    ranked = rank_jobs(profile, jobs)  # score and sort every job

    good_jobs = [j for j in ranked if j["match"]["total"] >= GOOD_MATCH]  # jobs scoring 50 or more
    open_jobs = [j for j in ranked if not j["match"]["blocked"]]  # jobs the user is allowed to apply to
    top_jobs = open_jobs[:top_n]  # the best few the user can actually apply to

    labels = Counter(j["match"]["label"] for j in ranked)  # e.g. {"Strong": 1, "Good": 2, ...}
    label_text = ", ".join(f"{name} {count}" for name, count in labels.items())  # e.g. "Strong 1, Good 2, Weak 3, Blocked 8"
    need_more_search = len(good_jobs) < min_good  # True if we don't have enough good matches yet

    summary = (  # one short line the LLM can read to decide what to do next
        f"{len(good_jobs)} good matches out of {len(ranked)} jobs ({label_text}). "  # how it went
        f"{'Need more searching.' if need_more_search else 'Enough good matches.'}"  # what it means
    )  # end of summary

    return {  # everything goes back as plain, JSON-friendly data
        "ranked": ranked,  # all jobs, best first, each with "match" and "rank"
        "top_jobs": top_jobs,  # the best open jobs (used for the cover letter)
        "good_count": len(good_jobs),  # how many jobs scored 50+
        "need_more_search": need_more_search,  # the flag Day 5 uses to loop back to search
        "summary": summary,  # short text for the LLM and for printing
    }  # end of result