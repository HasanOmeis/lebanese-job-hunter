"""Score how well the user's experience fits a job's experience needs."""  # file description

import re  # regular expressions, for whole-word matching

from src.match.models import UserProfile  # the user profile form

LEVEL_YEARS = [  # seniority words and their typical years, highest level first so it wins
    ("principal", 10),  # principal engineer, about 10 years
    ("staff", 8),  # staff engineer, about 8 years
    ("lead", 7),  # lead engineer, about 7 years
    ("senior", 5),  # senior engineer, about 5 years
    ("mid", 2),  # mid-level, about 2 years
    ("intermediate", 2),  # another word for mid-level
    ("junior", 0),  # junior, no experience needed
    ("entry", 0),  # entry level, no experience needed
    ("new grad", 0),  # new graduate, no experience needed
    ("graduate", 0),  # graduate role, no experience needed
    ("intern", 0),  # internship, no experience needed
]  # end of list

NO_INFO_SCORE = 0.5  # neutral score when the job says nothing about experience


def detect_level(text: str) -> tuple[str, int] | None:  # find a seniority word in some text
    text = (text or "").lower()  # lowercase, and treat None as empty text
    for word, years in LEVEL_YEARS:  # check from highest level to lowest
        if re.search(rf"\b{word}\b", text):  # whole-word match, e.g. "lead" but not "leadership"
            return word, years  # found it: the word and its typical years
    return None  # no seniority word found


def gap_to_score(gap: float) -> float:  # turn "years short" into a score
    if gap <= 0:  # the user has enough years
        return 1.0  # perfect fit
    if gap <= 1:  # up to 1 year short
        return 0.8  # still a good fit
    if gap <= 2:  # up to 2 years short
        return 0.6  # worth a try
    if gap <= 4:  # up to 4 years short
        return 0.3  # a stretch
    return 0.1  # far too senior for now


def experience_score(profile: UserProfile, job: dict) -> dict:  # score one job dict for one user
    reasons = []  # short sentences explaining the score
    years_needed = None  # filled in below if we find a requirement

    min_years = job.get("min_years_experience")  # e.g. 3, or None if not stated
    if isinstance(min_years, (int, float)) and min_years > 0:  # the post states a real number of years
        years_needed = min_years  # stated years win: they are a fact from the post
        reasons.append(f"Asks for {min_years:g}+ years")  # :g prints 3.0 as 3
    else:  # no years stated, so fall back to the seniority level
        level = detect_level(job.get("seniority")) or detect_level(job.get("title"))  # try the field first, then the title
        if level:  # a seniority word was found
            word, level_years = level  # unpack it, e.g. ("senior", 5)
            years_needed = level_years  # use the typical years for that level
            reasons.append(f"{word.title()} level (usually ~{level_years} years)")  # explain it

    if years_needed is None:  # no years and no level found
        reasons.append("Experience not stated")  # explain it
        return {"score": NO_INFO_SCORE, "years_needed": None, "reasons": reasons}  # neutral result

    gap = years_needed - profile.years_experience  # how many years short (negative = more than enough)
    score = gap_to_score(gap)  # turn the gap into a score

    if gap <= 0:  # the user meets the requirement
        reasons.append(f"You have {profile.years_experience:g} years: enough")  # explain it
    else:  # the user is short
        reasons.append(f"You have {profile.years_experience:g} years: {gap:g} short")  # explain it

    return {"score": score, "years_needed": years_needed, "reasons": reasons}  # final result for this job