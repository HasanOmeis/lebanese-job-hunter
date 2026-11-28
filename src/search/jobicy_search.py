# jobicy_search.py: get remote jobs from Jobicy's free public API (no key needed)

import html  # built-in module; html.unescape() turns codes like &amp; back into normal characters like &
import re  # built-in module for "regular expressions" (text patterns); we use it to remove HTML tags

import requests  # simple library for calling web APIs

from src.config import MAX_TEXT_CHARS  # the shared text length limit from config.py
from src.search.models import JobResult  # the shared shape every job result must have

JOBICY_URL = "https://jobicy.com/api/v2/remote-jobs"  # Jobicy's API address


def clean_html(text: str) -> str:  # turn an HTML job description into plain text
    """Remove HTML tags and extra spaces from a piece of text."""  # docstring: what this function does
    text = re.sub(r"<[^>]+>", " ", text)  # replace every tag like <p> or </li> with a space
    text = html.unescape(text)  # turn codes like &amp; and &hellip; into & and …
    text = re.sub(r"\s+", " ", text)  # squeeze runs of spaces and new lines into one space
    return text.strip()  # remove spaces at the start and end, then hand the text back


def search_jobicy(keyword: str, count: int = 10, geo: str | None = None) -> list[JobResult]:  # fetch remote jobs and return JobResult objects
    """Get remote jobs from Jobicy for a keyword (and optional region) as a list of JobResult."""  # docstring: what this function does
    params = {"count": count, "tag": keyword}  # the filters we send: how many jobs, and the search keyword
    if geo:  # only if a region was given, e.g. "emea" or "anywhere"
        params["geo"] = geo  # add the region filter too
    response = requests.get(JOBICY_URL, params=params, timeout=30)  # call the API; give up after 30 seconds
    response.raise_for_status()  # stop with an error if Jobicy answered with a problem code (like 403 or 500)
    data = response.json()  # turn the answer's JSON text into a Python dictionary
    jobs = []  # an empty list; we'll add one JobResult per job
    for item in data.get("jobs", []):  # go through each job; .get() gives an empty list if "jobs" is missing
        title = clean_html(item.get("jobTitle", "Untitled"))  # the job title, with codes like &#038; turned into &
        company = clean_html(item.get("companyName", "Unknown"))  # the employer, cleaned the same way
        regions = clean_html(item.get("jobGeo", "Unknown"))  # which regions can apply, e.g. "USA" or "Anywhere"
        level = clean_html(item.get("jobLevel", "Unknown"))  # seniority, e.g. "Senior"
        details = (  # a short header with key facts, placed before the description; the brackets join the lines below
            f"Company: {company}\n"  # the employer
            f"Location: {regions} (remote)\n"  # all Jobicy jobs are remote, but only for these regions; Day 4 uses this
            f"Level: {level}\n\n"  # seniority, then an empty line
        )  # end of the header
        description = clean_html(item.get("jobDescription", ""))  # the full description as plain text
        job = JobResult(  # fill in our shared job form
            title=f"{title} at {company}",  # e.g. "ML Engineer at Monzo"
            link=item.get("url", ""),  # the original Jobicy post; Jobicy asks that we always link back to it
            source="jobicy",  # mark which source found it, so we can credit Jobicy
            text=(details + description)[:MAX_TEXT_CHARS],  # header + description, cut at the shared limit like Exa
        )  # end of the JobResult
        jobs.append(job)  # add this job to the end of our list
    return jobs  # hand the finished list back to whoever called search_jobicy()