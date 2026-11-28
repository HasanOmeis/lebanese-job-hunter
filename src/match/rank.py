"""Score every job and sort them from best to worst match."""  # file description

from src.match.models import UserProfile  # the user profile form
from src.match.total_score import score_job  # scores one job (0-100 + reasons)


def sort_key(item: dict) -> tuple[int, float]:  # what to sort by for one ranked job
    match = item["match"]  # the match result stored on this job
    return match["total"], match["parts"]["skills"]  # total first; skills score breaks ties


def rank_jobs(profile: UserProfile, jobs: list[dict]) -> list[dict]:  # score and sort a list of job dicts
    ranked = []  # scored jobs go here
    for job in jobs:  # go through every job
        match = score_job(profile, job)  # total, label, reasons, skills...
        ranked.append({**job, "match": match})  # copy all job fields and add the match result

    ranked.sort(key=sort_key, reverse=True)  # highest total first, ties broken by skills

    for position, item in enumerate(ranked, start=1):  # count from 1, not 0
        item["rank"] = position  # 1 = best match

    return ranked  # the sorted list, each job now has "match" and "rank"