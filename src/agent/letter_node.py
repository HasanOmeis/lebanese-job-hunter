from src.letter.background import MY_BACKGROUND   # my real facts (my name goes under the sign-off)
from src.letter.context import build_letter_context  # picks the facts for one job (no Gemini)
from src.letter.letter_tools import safe_write_letter, check_letter, letter_to_text  # write safely, check, make text


def make_letter_node(writer=safe_write_letter):   # builds the letter node; the writer can be swapped (a fake one in tests)
    def letter_node(state: dict) -> dict:         # the LangGraph node: cover letter for the top job
        if not state["top_jobs"]:                 # no open job was found this run
            return {"cover_letter": {}, "log": ["Letter: skipped (no top job)."]}  # nothing to write, just log it
        job = state["top_jobs"][0]                # the best job
        title = job.get("title") or "the role"    # job title for the log
        company = job.get("company") or "unknown company"  # company for the log
        context = build_letter_context(state["profile"], job)  # facts for this job (plain Python)
        letter = writer(context)                  # write the letter (1 Gemini request with the real writer)
        tag = "Letter (Gemini)" if writer is safe_write_letter else "Letter (fake)"  # log label; run.py will count "Letter (Gemini)" lines
        if letter is None:                        # every attempt failed (timeouts or daily quota)
            return {"cover_letter": {}, "log": [f"{tag}: failed for {title} at {company}; no letter this run."]}  # the run still finishes
        problems = check_letter(letter, job)      # plain-Python quality checks
        words = letter.body_word_count()          # body length
        status = "checks passed" if not problems else f"{len(problems)} check problem(s): {'; '.join(problems)}"  # short check result
        return {                                  # only the fields this node changes
            "cover_letter": {                     # everything about the letter
                "job_title": title,               # which job
                "company": company,               # which company
                "link": job.get("link", ""),      # the job's link (to apply)
                "words": words,                   # body word count
                "problems": problems,             # checker results (empty list = passed)
                "letter": letter.model_dump(),    # the 4 boxes as a dict (subject, greeting, paragraphs, closing)
                "text": letter_to_text(letter, MY_BACKGROUND["name"]),  # ready-to-copy text with my name
            },                                    # end of cover_letter
            "log": [f"{tag}: {title} at {company}, {words} words, {status}"],  # one log line (ADDED to the log)
        }                                         # end of the returned dict
    return letter_node                            # hand back the node function (it remembers which writer to use)


letter_node = make_letter_node()                  # the real node (uses Gemini through safe_write_letter)