# tests/background_check.py
# Prints my fact sheet and shows how the project skills look after cleaning (no Gemini).

from src.letter.background import MY_BACKGROUND  # the fact sheet we just made
from src.extract.skills import normalize_skills  # the same skill cleaner the job posts use

print("Name:", MY_BACKGROUND["name"])  # should print Hasan Omeis
print("Education:", MY_BACKGROUND["education"])  # my degree
print("Experience:", MY_BACKGROUND["experience"])  # Upwork line
print("Projects:", len(MY_BACKGROUND["projects"]))  # 4 (or 3 if you removed the Paperwork Guide)
print()  # empty line

all_skills = set()  # every skill across all projects, with no repeats
for project in MY_BACKGROUND["projects"]:  # go through each project
    cleaned = normalize_skills(project["skills"])  # clean the names the same way as job skills
    all_skills.update(cleaned)  # add them to the big set
    print(f"{project['name']} ({project['type']})")  # project title line
    print("   skills after cleaning:", cleaned)  # see if any names changed
    print("   highlights:", len(project["highlights"]))  # how many facts it has
print()  # empty line
print("Skills proven by projects:", len(all_skills))  # total unique skills
print(sorted(all_skills))  # alphabetical list