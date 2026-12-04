# src/letter/letter_tools.py
# Safe letter writing (retries), plain-Python quality checks, and turning a letter into text.

import re  # regular expressions, for whole-word searches
import time  # to wait between retries
from src.letter.writer import write_letter  # the Gemini letter writer (Step 5)

MIN_WORDS = 140  # shortest body we accept (rule asks 160, small slack)
MAX_WORDS = 220  # longest body we accept (rule asks 200, small slack)
LABELS = ["fact sheet", "matched skills", "proof projects", "[", "]"]  # leftovers that must never appear
BANNED = [  # clichés and stiff words from the writer rules
    "i am writing to express", "passionate", "perfect fit", "dynamic", "synergy",  # cliché phrases
    "hit the ground running", "thrilled", "aligns", "utilize", "leverage",  # more clichés
    "furthermore", "effectively", "seamlessly",  # stiff connector words
]  # end of the banned list


def safe_write_letter(context, attempts=3):  # writes a letter, retrying on errors; returns None if all fail
    for attempt in range(1, attempts + 1):  # attempt 1, 2, 3
        try:  # try one Gemini call
            return write_letter(context)  # success → return the CoverLetter right away
        except Exception as error:  # something went wrong (timeout, rate limit, quota...)
            message = str(error)  # error text, to look inside it
            if "PerDay" in message:  # daily quota used up
                print("Daily Gemini quota reached; no letter today (resets ~10 AM Beirut).")  # explain
                return None  # retrying won't help, stop now
            print(f"Letter attempt {attempt}/{attempts} failed: {message[:150]}")  # short error print
            if attempt == attempts:  # that was the last try
                break  # leave the loop
            if "429" in message or "RESOURCE_EXHAUSTED" in message:  # per-minute rate limit
                wait = 60  # wait a full minute
            else:  # any other error (timeout, network)
                wait = 5 * attempt  # 5s, then 10s
            print(f"Waiting {wait}s before trying again...")  # tell the user
            time.sleep(wait)  # pause
    return None  # every attempt failed


def _has_word(text, word):  # True if word appears as a whole word in text
    return re.search(r"\b" + re.escape(word) + r"\b", text) is not None  # \b = word edge


def check_letter(letter, job):  # returns a list of problems; empty list = letter passed
    problems = []  # collect problems here
    body = " ".join(letter.paragraphs)  # the 3 paragraphs as one text
    full = f"{letter.subject} {letter.greeting} {body} {letter.closing}".lower()  # everything, lowercase

    words = letter.body_word_count()  # body length
    if words < MIN_WORDS or words > MAX_WORDS:  # outside the accepted range
        problems.append(f"Body has {words} words (allowed {MIN_WORDS}-{MAX_WORDS})")  # report it

    company = (job.get("company") or "").strip()  # company name from the job
    if company and company.lower() not in full:  # company known but never named
        problems.append(f"Company '{company}' is not named")  # report it

    for skill in job.get("match", {}).get("missing_skills", []):  # each skill I don't have
        skill = skill.lower()  # lowercase for searching
        forms = {skill, skill.rstrip("s")}  # plural and singular (chatbots / chatbot)
        if any(_has_word(full, form) for form in forms if form):  # any form found?
            problems.append(f"Mentions missing skill '{skill}'")  # report it

    for label in LABELS:  # each forbidden leftover
        if label in full:  # found in the letter
            problems.append(f"Contains leftover '{label}'")  # report it

    for phrase in BANNED:  # each banned cliché
        if phrase in full:  # found (also catches 'utilizes', 'leveraging')
            problems.append(f"Uses banned word/phrase '{phrase}'")  # report it

    if not re.search(r"\d", letter.paragraphs[1]):  # no digit at all in paragraph 2
        problems.append("Paragraph 2 has no concrete number")  # report it

    return problems  # the list (empty = passed)


def letter_to_text(letter, name):  # turns a CoverLetter into ready-to-copy text
    parts = [f"Subject: {letter.subject}", "", letter.greeting, ""]  # subject, blank, greeting, blank
    for paragraph in letter.paragraphs:  # each body paragraph
        parts.append(paragraph.strip())  # the paragraph without extra spaces
        parts.append("")  # blank line after it
    parts.append(letter.closing)  # sign-off
    parts.append(name)  # my name under it
    return "\n".join(parts)  # join with new lines