"""Score how well the user's skills match a job's skills."""  # file description

REQUIRED_WEIGHT = 0.8  # required skills give 80% of the skill score
NICE_WEIGHT = 0.2  # nice-to-have skills give the other 20%
NO_SKILLS_SCORE = 0.5  # neutral score when a job lists no skills at all


def skill_score(user_skills: list[str], required: list[str], nice: list[str]) -> dict:  # all lists already normalized
    user_set = set(user_skills)  # turn the user's skills into a set for fast comparing
    required_set = set(required)  # the job's required skills as a set
    nice_set = set(nice) - required_set  # nice-to-have skills, minus any also listed as required (no double counting)

    matched_required = sorted(required_set & user_set)  # required skills the user has, sorted A-Z
    missing_required = sorted(required_set - user_set)  # required skills the user lacks
    matched_nice = sorted(nice_set & user_set)  # nice-to-have skills the user has

    if required_set and nice_set:  # the job lists both kinds of skills
        required_part = len(matched_required) / len(required_set)  # share of required skills matched (0 to 1)
        nice_part = len(matched_nice) / len(nice_set)  # share of nice-to-have skills matched (0 to 1)
        score = REQUIRED_WEIGHT * required_part + NICE_WEIGHT * nice_part  # mix them 80/20
    elif required_set:  # the job lists only required skills
        score = len(matched_required) / len(required_set)  # required skills count for 100%
    elif nice_set:  # the job lists only nice-to-have skills
        score = len(matched_nice) / len(nice_set)  # nice-to-have skills count for 100%
    else:  # the job lists no skills at all
        score = NO_SKILLS_SCORE  # we can't judge, so give a neutral score

    return {  # send back the score and the details behind it
        "score": round(score, 2),  # the skill score, rounded to 2 decimals
        "matched_required": matched_required,  # used later for reasons and the cover letter
        "missing_required": missing_required,  # used later for reasons ("missing: docker")
        "matched_nice": matched_nice,  # bonus skills the user has
        "required_count": len(required_set),  # how many required skills the job listed
    }  # end of result