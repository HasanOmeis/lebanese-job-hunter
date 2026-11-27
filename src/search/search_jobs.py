# search_jobs.py: one function that searches every source, merges the results and removes duplicates

from src.search.exa_search import search_exa  # Lebanese and regional job boards (through Exa)
from src.search.jobicy_search import search_jobicy  # remote jobs (Jobicy's free API)
from src.search.models import JobResult  # the shared shape every job result must have


def normalize_link(link: str) -> str:  # turn a link into a simple form, so the same job always gives the same text
    """Lower-case the link and drop anything after '?' or '#', plus a trailing '/'."""  # docstring: what this function does
    link = link.lower()  # "Bayt.com/Job" and "bayt.com/job" become the same
    link = link.split("?")[0]  # split() cuts the text at "?"; [0] keeps the part before it (drops tracking codes)
    link = link.split("#")[0]  # same idea for "#" (drops jumps to a section of the page)
    return link.rstrip("/")  # rstrip("/") removes a "/" at the end, so ".../job/" and ".../job" match


def remove_duplicates(jobs: list[JobResult]) -> list[JobResult]:  # keep only the first copy of each job
    """Return the jobs with repeated links removed, keeping the original order."""  # docstring: what this function does
    seen = set()  # a set is a collection with no repeats; it remembers links we've already kept
    unique_jobs = []  # the jobs we keep
    for job in jobs:  # go through every job, in order
        key = normalize_link(job.link)  # the simple form of this job's link
        if key in seen:  # we already kept a job with this link
            continue  # skip this copy
        seen.add(key)  # remember this link
        unique_jobs.append(job)  # keep this job
    return unique_jobs  # hand back the list without duplicates


def search_jobs(role: str, location: str = "Lebanon", max_per_source: int = 5) -> list[JobResult]:  # the one search function the agent will use
    """Search all sources for a role and location, and return one merged list without duplicates."""  # docstring: what this function does
    all_jobs = []  # every job from every source goes here first

    try:  # try the Exa search; if it fails, the program keeps going instead of crashing
        exa_query = f"{role} job {location}"  # e.g. "machine learning engineer job Lebanon"
        all_jobs += search_exa(exa_query, num_results=max_per_source)  # += adds Exa's jobs to the end of the list
    except Exception as error:  # any error from Exa (no internet, bad key, no credit...) lands here
        print(f"Warning: Exa search failed: {error}")  # say what went wrong, then carry on with the other source

    try:  # try the Jobicy search the same way
        all_jobs += search_jobicy(role, count=max_per_source)  # Jobicy gets only the role: its jobs are remote, so no city
    except Exception as error:  # any error from Jobicy lands here
        print(f"Warning: Jobicy search failed: {error}")  # say what went wrong, then carry on

    return remove_duplicates(all_jobs)  # merge done: remove repeats and hand back the final list