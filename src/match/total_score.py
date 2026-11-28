"""Combine skill, location and experience scores into one 0-100 match score."""  # file description

from src.extract.skills import normalize_skills  # same skill cleaner, re-run so new aliases apply to saved jobs
from src.match.experience_score import experience_score  # experience part (0 to 1)
from src.match.location_score import location_score  # location part (0 to 1) + blocked flag
from src.match.models import UserProfile  # the user profile form
from src.match.skill_score import skill_score  # skills part (0 to 1)

WEIGHTS = {"skills": 0.5, "location": 0.3, "experience": 0.2}  # how much each part counts (adds up to 1.0)
STRONG_MATCH = 70  # total at or above this = "Strong"
GOOD_MATCH = 50  # total at or above this = "Good"
MAX_MISSING_SHOWN = 5  # show at most 5 missing skills in the reasons, so the text stays short


def skill_reasons(result: dict) -> list[str]:  # turn a skill_score() result into readable sentences
    reasons = []  # sentences go here
    if result["required_count"]:  # the job lists required skills
        matched = len(result["matched_required"])  # how many required skills the user has
        reasons.append(f"Matches {matched}/{result['required_count']} required skills")  # e.g. "Matches 3/8 required skills"
    else:  # the job lists no required skills
        reasons.append("No required skills listed")  # explain it
    if result["missing_required"]:  # the user lacks some required skills
        shown = result["missing_required"][:MAX_MISSING_SHOWN]  # take only the first few
        extra = len(result["missing_required"]) - len(shown)  # how many we didn't show
        more = f" (+{extra} more)" if extra > 0 else ""  # e.g. " (+16 more)", or nothing
        reasons.append(f"Missing: {', '.join(shown)}{more}")  # e.g. "Missing: aws, docker"
    if result["matched_nice"]:  # the user has some nice-to-have skills
        reasons.append(f"Bonus skills: {', '.join(result['matched_nice'])}")  # e.g. "Bonus skills: pandas"
    return reasons  # send the sentences back


def score_job(profile: UserProfile, job: dict) -> dict:  # score one job dict for one user
    required = normalize_skills(job.get("required_skills") or [])  # re-clean required skills with today's aliases
    nice = normalize_skills(job.get("nice_to_have_skills") or [])  # re-clean nice-to-have skills the same way

    skills = skill_score(profile.skills, required, nice)  # skills part, using the re-cleaned lists
    location = location_score(profile, job)  # location part
    experience = experience_score(profile, job)  # experience part

    parts = {  # the three part scores, each 0 to 1
        "skills": skills["score"],  # skill fit
        "location": location["score"],  # location fit
        "experience": experience["score"],  # experience fit
    }  # end of parts

    if location["blocked"]:  # the user's country can't apply
        total = 0  # blocked jobs get 0 but stay in the list
        label = "Blocked"  # mark them clearly
    else:  # the user can apply
        weighted = sum(WEIGHTS[name] * value for name, value in parts.items())  # e.g. 0.5*0.31 + 0.3*0.9 + 0.2*0.6
        total = round(weighted * 100)  # turn 0-1 into a whole number 0-100
        if total >= STRONG_MATCH:  # high score
            label = "Strong"  # strong match
        elif total >= GOOD_MATCH:  # middle score
            label = "Good"  # good match
        else:  # low score
            label = "Weak"  # weak match

    return {  # everything later steps need
        "total": total,  # the 0-100 match score
        "label": label,  # Strong / Good / Weak / Blocked
        "blocked": location["blocked"],  # True if region-locked
        "parts": parts,  # the three part scores, for checking
        "reasons": skill_reasons(skills) + location["reasons"] + experience["reasons"],  # all reasons in one list
        "matched_skills": skills["matched_required"] + skills["matched_nice"],  # user skills the job wants (for the cover letter)
        "missing_skills": skills["missing_required"],  # required skills the user lacks
    }  # end of result