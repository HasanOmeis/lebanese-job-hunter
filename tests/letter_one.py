# tests/letter_one.py
# Writes ONE real cover letter for the top job (uses 1 Gemini request).

import json  # to read the saved run file
import time  # to measure how long Gemini takes
from src.letter.context import build_letter_context  # picks the facts
from src.letter.writer import write_letter  # asks Gemini to write
from src.letter.background import MY_BACKGROUND  # for my name under the sign-off

with open("data/agent_run.json", encoding="utf-8") as f:  # open the last agent run
    run = json.load(f)  # load it as a dict

job = run["top_jobs"][0]  # the best job
context = build_letter_context(run["profile"], job)  # facts for this job

start = time.time()  # start the timer
letter = write_letter(context)  # 1 Gemini request
seconds = time.time() - start  # how long it took

print("Subject:", letter.subject)  # subject line
print()  # empty line
print(letter.greeting)  # greeting
print()  # empty line
for paragraph in letter.paragraphs:  # each of the 3 paragraphs
    print(paragraph)  # print the paragraph
    print()  # empty line between paragraphs
print(letter.closing)  # sign-off
print(MY_BACKGROUND["name"])  # my name, added by our code
print()  # empty line
print(f"Body words: {letter.body_word_count()} (target 160-200) | took {seconds:.1f}s")  # length + time

text = " ".join(letter.paragraphs).lower()  # whole body in lowercase for searching
for skill in job["match"].get("missing_skills", []):  # each skill I don't have
    found = skill.lower() in text  # is it in the letter?
    print(f"Missing skill '{skill}':", "FOUND (problem)" if found else "not mentioned (good)")  # quick honesty check