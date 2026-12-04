# src/letter/context.py
# Picks the facts for ONE job: matched skills + the projects that prove them. Missing skills stay out.

from src.extract.skills import normalize_skills  # same skill cleaner used everywhere
from src.letter.background import MY_BACKGROUND  # my real facts (the only allowed facts)

MAX_PROJECTS = 2  # how many projects the letter uses as proof (keeps it short)


def pick_projects(matched, projects, max_projects=MAX_PROJECTS):  # chooses the projects that prove the most matched skills
    scored = []  # will hold (overlap_count, position, project, overlap_list)
    for position, project in enumerate(projects):  # go through each project with its position number
        project_skills = set(normalize_skills(project["skills"]))  # this project's skills, cleaned
        overlap = [s for s in matched if s in project_skills]  # matched skills this project proves (keeps job order)
        scored.append((len(overlap), position, project, overlap))  # save it with its overlap count
    scored.sort(key=lambda item: (-item[0], item[1]))  # most overlap first; ties keep the CV order
    chosen = [item for item in scored if item[0] > 0][:max_projects]  # only projects that prove at least 1 skill
    if not chosen:  # no project proves any matched skill
        chosen = scored[:1]  # fall back to the first project so the letter still has proof
    return [  # build a small dict for each chosen project
        {  # one chosen project
            "name": project["name"],  # project name
            "type": project["type"],  # kind of project
            "skills_shown": overlap,  # matched skills this project proves
            "highlights": project["highlights"],  # its real results
        }  # end of one chosen project
        for _, _, project, overlap in chosen  # unpack each chosen item
    ]  # end of the list


def build_letter_context(profile, job, background=MY_BACKGROUND):  # all the facts the letter needs for one job
    match = job.get("match", {})  # Day 4 scoring result (empty dict if missing)
    matched = normalize_skills(match.get("matched_skills", []))  # skills I have that the job wants, cleaned
    return {  # the context dict
        "applicant": {  # facts about me
            "name": background["name"],  # my name
            "headline": background["headline"],  # one-line summary
            "location": background["location"],  # where I live
            "education": background["education"],  # degree
            "experience": background["experience"],  # Upwork line
            "languages": background["languages"],  # spoken languages
            "target_role": profile.get("target_role", ""),  # the role I'm aiming for
        },  # end of applicant
        "job": {  # facts about the job
            "title": job.get("title") or "the role",  # job title (safe default if empty)
            "company": job.get("company") or "your company",  # company name (safe default if empty)
            "location": job.get("location") or "",  # job location
            "work_type": job.get("work_type") or "unknown",  # remote / hybrid / on-site / unknown
            "summary": job.get("summary") or "",  # short job summary from Day 3 extraction
        },  # end of job
        "matched_skills": matched,  # the only skills the letter may mention
        "projects": pick_projects(matched, background["projects"]),  # the proof projects
    }  # end of the context dict


def context_to_text(context):  # turns the context into the plain-text fact sheet Gemini will read
    a = context["applicant"]  # short name for the applicant part
    j = context["job"]  # short name for the job part
    lines = [  # start the fact sheet
        "JOB",  # section title
        f"- Title: {j['title']}",  # job title
        f"- Company: {j['company']}",  # company
        f"- Location: {j['location'] or 'not stated'} ({j['work_type']})",  # location + work type
        f"- Summary: {j['summary'] or 'not stated'}",  # job summary
        "",  # empty line
        "APPLICANT",  # section title
        f"- Name: {a['name']}",  # my name
        f"- Headline: {a['headline']}",  # my summary
        f"- Location: {a['location']}",  # where I live
        f"- Education: {a['education']}",  # degree
        f"- Experience: {a['experience']}",  # Upwork line
        f"- Languages: {', '.join(a['languages'])}",  # languages joined with commas
        "",  # empty line
        "MATCHED SKILLS (the only skills you may mention)",  # section title with the rule inside
        f"- {', '.join(context['matched_skills']) or 'none'}",  # matched skills joined with commas
        "",  # empty line
        "PROOF PROJECTS",  # section title
    ]  # end of the first lines
    for p in context["projects"]:  # add each proof project
        lines.append(f"- {p['name']} ({p['type']}); shows: {', '.join(p['skills_shown']) or 'general ML work'}")  # project line
        for h in p["highlights"]:  # each real result
            lines.append(f"    * {h}")  # indented highlight line
    return "\n".join(lines)  # join everything into one text with new lines