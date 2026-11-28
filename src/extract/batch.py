# batch.py: extract many job posts in a row, safely, with a pause between them

import time  # built-in module; time.sleep() pauses the program for some seconds

from src.extract.extractor import safe_extract_job  # extracts one job, returns None if it fails
from src.extract.models import JobPost  # the full job form (extracted fields + link + source)
from src.search.models import JobResult  # the Day 2 search result shape

PAUSE_SECONDS = 4  # wait 4s between jobs so we stay under the free tier's requests-per-minute limit


def extract_jobs(jobs: list[JobResult]) -> tuple[list[JobPost], list[JobResult]]:  # returns two lists: the jobs that worked, and the ones that failed
    """Extract every job in the list; failed jobs are collected instead of stopping the run."""  # docstring: what this function does
    extracted = []  # jobs that were extracted successfully
    failed = []  # jobs that failed after every retry
    for number, job in enumerate(jobs, start=1):  # go through each job; number counts from 1 instead of 0
        print(f"[{number}/{len(jobs)}] {job.source}: {job.title[:60]}")  # show progress, e.g. "[3/14] exa: AI Engineer..."
        post = safe_extract_job(job)  # extract it (retries are handled inside)
        if post is None:  # every attempt failed
            failed.append(job)  # remember it so we can retry later
        else:  # it worked
            extracted.append(post)  # add the filled-in JobPost to the results
            print(f"  ✅ {post.title} | {post.company} | {len(post.required_skills)} required skills")  # short summary of what was found
        if number < len(jobs):  # not the last job yet
            time.sleep(PAUSE_SECONDS)  # pause before the next job
    return extracted, failed  # hand back both lists