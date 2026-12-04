import json                                       # to save the result as a JSON file
import re                                         # regular expressions: to find numbers inside log lines
from datetime import datetime                     # to record when the run finished
from pathlib import Path                          # handles file paths the same way on Windows and Linux

from src.agent.graph import build_graph           # builds the real agent
from src.agent.state import make_start_state, MAX_ROUNDS, MAX_NEW_JOBS_PER_ROUND  # starting state + default limits

RUN_PATH = Path("data") / "agent_run.json"        # where the latest run is saved (data/ is not pushed to GitHub)
LETTER_PATH = Path("data") / "cover_letter.md"    # where the latest cover letter is saved as easy-to-copy text
GEMINI_LINES = ("Plan (Gemini)", "Replan (Gemini)", "Letter (Gemini)")  # log lines that each mean 1 Gemini request


def count_gemini_requests(log: list[str]) -> int:  # count Gemini requests from the step log
    text = "\n".join(log)                         # join all log lines into one text
    sent = sum(int(n) for n in re.findall(r"(\d+) sent to Gemini", text))  # extraction requests from the extract lines
    others = sum(1 for line in log if line.startswith(GEMINI_LINES))  # plan/replan/letter requests that used Gemini
    return others + sent                          # total requests this run


def save_letter_md(letter: dict, path) -> None:   # save the cover letter as a small Markdown file
    path = Path(path)                             # make sure it's a Path object
    path.parent.mkdir(exist_ok=True)              # create the data folder if needed
    problems = letter.get("problems") or ["none"]  # checker results, or "none" if it passed
    lines = [                                     # the file's lines
        f"# Cover letter: {letter['job_title']} at {letter['company']}",  # title line
        "",                                       # empty line
        f"- Job link: {letter.get('link') or 'not available'}",  # where to apply
        f"- Body words: {letter['words']}",       # length
        f"- Check problems: {'; '.join(problems)}",  # what to fix by hand (if anything)
        "",                                       # empty line
        "---",                                    # separator line
        "",                                       # empty line
        letter["text"],                           # the ready-to-copy letter
    ]                                             # end of lines
    with open(path, "w", encoding="utf-8") as f:  # open the file for writing (replaces the last letter)
        f.write("\n".join(lines) + "\n")          # write everything with new lines


def run_agent(                                    # run the whole agent once and return (and save) the result
    profile: dict,                                # the user's profile dict
    max_rounds: int = MAX_ROUNDS,                 # round limit (quota guard)
    max_new_jobs: int = MAX_NEW_JOBS_PER_ROUND,   # new jobs per round limit (quota guard)
    on_log=print,                                 # function called with every new log line (None = silent)
    save_path=RUN_PATH,                           # where to save the result (None = don't save)
    letter_path=LETTER_PATH,                      # where to save the cover letter text (None = don't save)
) -> dict:                                        # the result as a plain dict
    app = build_graph()                           # the real agent
    start = make_start_state(profile, max_rounds, max_new_jobs)  # starting state with these limits

    printed = 0                                   # how many log lines were already passed to on_log
    final = start                                 # will hold the last state snapshot
    for snapshot in app.stream(start, stream_mode="values"):  # full state after every node, live
        if on_log:                                # only if a log function was given
            for line in snapshot["log"][printed:]:  # the lines added since the last snapshot
                on_log(line)                      # hand each one to the log function
        printed = len(snapshot["log"])            # remember how many lines we've handled
        final = snapshot                          # keep the latest state

    result = {                                    # the parts of the final state worth keeping
        "finished_at": datetime.now().isoformat(timespec="seconds"),  # e.g. "2026-12-04T19:30:12"
        "profile": profile,                       # who the search was for
        "rounds": final["round"],                 # how many search rounds ran
        "used_queries": final["used_queries"],    # every phrase searched
        "gemini_requests": count_gemini_requests(final["log"]),  # quota used by this run
        "summary": final["summary"],              # the rank step's one-line summary
        "good_count": final["good_count"],        # how many Good/Strong matches
        "top_jobs": final["top_jobs"],            # the best open jobs
        "cover_letter": final.get("cover_letter", {}),  # the letter for the top job ({} if none)
        "ranked": final["ranked"],                # every job, best first, with match details
        "log": final["log"],                      # the full step log
    }

    if save_path:                                 # only save if a path was given
        path = Path(save_path)                    # make sure it's a Path object
        path.parent.mkdir(exist_ok=True)          # create the data folder if needed (no error if it exists)
        with open(path, "w", encoding="utf-8") as f:  # open the file for writing (replaces the last run)
            json.dump(result, f, ensure_ascii=False, indent=2)  # save it neatly, keeping Arabic text as-is
    if letter_path and result["cover_letter"]:    # only if a path was given AND a letter was written
        save_letter_md(result["cover_letter"], letter_path)  # save the easy-to-copy letter file
    return result                                 # give the result back to the caller