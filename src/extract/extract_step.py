# extract_step.py: the function the Day 5 LangGraph step calls; extracts job dicts and caches results by link

import json  # built-in module to read and write JSON files
from pathlib import Path  # handles file paths the same way on Windows and Linux

from src.extract.batch import extract_jobs  # extracts a list of jobs safely (retries, pauses)
from src.search.models import JobResult  # the Day 2 search result shape

CACHE_PATH = Path("data") / "extract_cache.json"  # saved extractions, one per job link (data/ is not pushed to GitHub)


def load_cache() -> dict[str, dict]:  # read the saved extractions; returns {link: extracted job dict}
    """Return the saved extractions, or an empty dict if there are none yet."""  # docstring: what this function does
    if not CACHE_PATH.exists():  # no cache file yet (first run)
        return {}  # start with an empty cache
    with open(CACHE_PATH, encoding="utf-8") as f:  # open the cache file as UTF-8
        return json.load(f)  # turn the JSON text back into a dict


def save_cache(cache: dict[str, dict]) -> None:  # write the extractions to disk; returns nothing
    """Save the cache dict to CACHE_PATH."""  # docstring: what this function does
    CACHE_PATH.parent.mkdir(exist_ok=True)  # make sure the data folder exists (no error if it already does)
    with open(CACHE_PATH, "w", encoding="utf-8") as f:  # open the cache file for writing (replaces the old version)
        json.dump(cache, f, indent=2, ensure_ascii=False)  # save it neatly, keeping special characters as they are


def extract_for_agent(jobs: list[dict]) -> list[dict]:  # job dicts from job_search in, extracted job dicts out
    """Extract every job, reusing cached results by link so a job is only sent to the LLM once."""  # docstring: what this function does
    cache = load_cache()  # the extractions we already have
    new_jobs = [JobResult(**job) for job in jobs if job["link"] not in cache]  # only jobs we have NOT extracted before
    print(f"Extract step: {len(jobs) - len(new_jobs)} from cache, {len(new_jobs)} new")  # show how many LLM requests this will use
    if new_jobs:  # there is at least one new job
        extracted, failed = extract_jobs(new_jobs)  # send only the new ones to the LLM
        for post in extracted:  # go through each newly extracted job
            cache[post.link] = post.model_dump()  # save it in the cache under its link
        save_cache(cache)  # write the updated cache to disk right away
        if failed:  # some jobs failed after every retry
            print(f"Extract step: {len(failed)} failed and were skipped")  # they'll be tried again next run (they're not cached)
    return [cache[job["link"]] for job in jobs if job["link"] in cache]  # the extracted jobs, in the same order as the input (failed ones left out)