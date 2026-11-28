# exa_search.py: search Lebanese and regional job boards through the Exa API

from exa_py import Exa  # Exa's official library: sends our searches to Exa and gives back results
from src import config  # our settings file (it holds EXA_API_KEY)
from src.config import MAX_TEXT_CHARS  # the shared text length limit from config.py
from src.search.models import JobResult  # the shared shape every job result must have

# The job boards we checked together (robots.txt allows reading their job posts)
JOB_BOARDS = [  # a list of website names; Exa will only search inside these
    "bayt.com",  # biggest Middle East job board
    "hirelebanese.com",  # Lebanese job board
    "jobsforlebanon.com",  # Lebanese job board
    "gulftalent.com",  # Gulf job board
]  # end of the list

# Parts of a link that mean "search-results page", which these sites ask robots not to read
BLOCKED_PATHS = [  # a list of text pieces; any link containing one of them is skipped
    "/en/jobs/",  # Bayt's English search pages
    "/ar/jobs/",  # Bayt's Arabic search pages
    "/fr/jobs/",  # Bayt's French search pages
    "/jobs/search",  # GulfTalent's search pages
]  # end of the list

# Endings that mean "list of many jobs", not one job post (single posts end with an ID number)
LIST_PAGE_ENDINGS = [  # a list of link endings to skip
    "-jobs/",  # e.g. bayt.com/en/lebanon/jobs/ai-engineering-jobs/
]  # end of the list


def is_allowed_link(link: str) -> bool:  # True if the link is a single job post we may read
    """Return False for blocked search pages and for list pages."""  # docstring: what this function does
    for path in BLOCKED_PATHS:  # check the link against each blocked piece, one by one
        if path in link:  # "in" checks whether that piece appears anywhere inside the link
            return False  # blocked page: tell the caller to skip it
    for ending in LIST_PAGE_ENDINGS:  # check the link against each list-page ending, one by one
        if link.endswith(ending):  # endswith() checks only the very end of the link
            return False  # a list page, not one job: skip it
    return True  # nothing matched: this link is a single job post


def search_exa(query: str, num_results: int = 10) -> list[JobResult]:  # search the boards and return JobResult objects
    """Search the chosen job boards with Exa and return a list of JobResult."""  # docstring: what this function does
    config.check_settings()  # stop early with a clear message if a key is missing
    exa = Exa(api_key=config.EXA_API_KEY)  # create the Exa client using our key from .env
    response = exa.search(  # send one search to Exa and wait for the answer
        query,  # what to look for, e.g. "machine learning engineer Lebanon"
        num_results=num_results,  # how many results to ask for (each one uses search credit)
        include_domains=JOB_BOARDS,  # only look inside our 4 checked job boards
        contents={"text": {"max_characters": MAX_TEXT_CHARS}},  # also return each page's text, cut at the shared limit
    )  # end of the search call
    jobs = []  # an empty list; we'll add one JobResult per good result
    for result in response.results:  # go through each result Exa sent back
        if not is_allowed_link(result.url):  # a blocked page or a list page
            continue  # skip it and move to the next result
        job = JobResult(  # fill in our shared job form
            title=result.title or "Untitled",  # the page title, or "Untitled" if Exa found none
            link=result.url,  # the address of the original job post
            source="exa",  # mark which source found it
            text=result.text or "",  # the page text, or empty text if Exa sent none
        )  # end of the JobResult
        jobs.append(job)  # add this job to the end of our list
    return jobs  # hand the finished list back to whoever called search_exa()