"""Score how well a job's location, work type and employment type fit the user."""  # file description

from src.match.models import UserProfile  # the user profile form

OPEN_TO_LEBANON = {"lebanon", "mena", "middle east", "emea", "worldwide", "anywhere", "global"}  # region words that include Lebanon
UNKNOWN_VALUES = {"", "unknown", "not specified", "none", "n/a"}  # values that mean "the post didn't say"


def _clean(value) -> str:  # helper: turn any value into lowercase text without extra spaces
    if value is None:  # the field is missing or empty
        return ""  # treat it as empty text
    return str(value).strip().lower()  # e.g. " Remote " -> "remote"


def region_allows(country: str, allowed_regions: list[str] | None) -> tuple[bool, list[str]]:  # can someone in this country apply?
    regions = [r for r in (allowed_regions or []) if _clean(r) not in UNKNOWN_VALUES]  # keep only real region names
    if not regions:  # the job names no regions
        return True, []  # no lock, anyone can apply
    words = OPEN_TO_LEBANON | {_clean(country)}  # region words that include the user (| joins two sets)
    for region in regions:  # check each allowed region
        region_text = _clean(region)  # lowercase version, e.g. "usa only"
        if any(word in region_text for word in words):  # does this region include the user?
            return True, regions  # yes, the user can apply
    return False, regions  # no region includes the user: locked out


def location_score(profile: UserProfile, job: dict) -> dict:  # score one job dict for one user
    reasons = []  # short sentences explaining the score

    allowed, regions = region_allows(profile.country, job.get("allowed_regions"))  # check the region lock first
    if not allowed:  # the user's country isn't allowed
        reasons.append(f"Only open to: {', '.join(regions)}")  # e.g. "Only open to: USA, Canada"
        return {"score": 0.0, "blocked": True, "reasons": reasons}  # stop here, the job is out of reach

    work_type = _clean(job.get("work_type"))  # e.g. "remote", "hybrid", "unknown"
    location = _clean(job.get("location"))  # e.g. "beirut, lebanon"
    shown_location = job.get("location")  # original spelling, for the reasons text
    cities = [_clean(c) for c in profile.preferred_cities]  # the user's cities in lowercase
    country = _clean(profile.country)  # the user's country in lowercase

    location_known = location not in UNKNOWN_VALUES  # True if the post gives a location
    in_city = location_known and any(city in location for city in cities)  # True if the job is in one of the user's cities
    in_country = location_known and bool(country) and country in location  # True if the job is in the user's country

    if "remote" in work_type:  # a remote job
        if profile.remote_ok:  # the user accepts remote work
            score = 1.0  # perfect fit
            reasons.append("Remote job")  # explain it
        else:  # the user wants on-site only
            score = 0.2  # poor fit
            reasons.append("Remote job, but you prefer on-site")  # explain it

    elif work_type in UNKNOWN_VALUES:  # the post didn't say remote or on-site, so judge by location
        if in_city:  # the job is in the user's city
            score = 0.9  # very likely a good fit
            reasons.append(f"Work type not stated, job is in {shown_location} (your city)")  # explain it
        elif in_country:  # the job is in the user's country, other city
            score = 0.7  # good fit, some travel maybe
            reasons.append(f"Work type not stated, job is in {shown_location} (your country)")  # explain it
        elif not location_known:  # no work type and no location
            score = 0.5  # neutral, we can't judge
            reasons.append("Work type and location not stated")  # explain it
        else:  # the job is abroad and might be on-site
            score = 0.3  # risky fit
            reasons.append(f"Work type not stated, job is in {shown_location} (abroad)")  # explain it

    else:  # an on-site or hybrid job
        if not profile.onsite_ok:  # the user wants remote only
            score = 0.1  # very poor fit
            reasons.append(f"{work_type.title()} job, but you want remote only")  # explain it
        elif not location_known:  # no location given
            score = 0.5  # neutral, we can't judge
            reasons.append(f"{work_type.title()} job, location not stated")  # explain it
        elif in_city:  # the job is in the user's city
            score = 1.0  # perfect fit
            reasons.append(f"{work_type.title()} in {shown_location} (your city)")  # explain it
        elif in_country:  # the job is in the user's country, other city
            score = 0.7  # good fit, some travel
            reasons.append(f"{work_type.title()} in {shown_location} (your country, other city)")  # explain it
        else:  # the job is on-site abroad
            score = 0.1  # very poor fit
            reasons.append(f"{work_type.title()} in {shown_location}: you'd need to move")  # explain it

    employment = _clean(job.get("employment_type"))  # e.g. "full-time", "contract", "unknown"
    if profile.full_time_only and employment not in UNKNOWN_VALUES and "full" not in employment:  # known and not full-time
        score *= 0.5  # cut the score in half
        reasons.append(f"Not full-time ({employment})")  # explain it

    return {"score": round(score, 2), "blocked": False, "reasons": reasons}  # final result for this job