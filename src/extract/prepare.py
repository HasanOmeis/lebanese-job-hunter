# prepare.py: tidy a job post's text before sending it to the LLM

import re  # built-in module for regular expressions (text patterns)

from src.config import MAX_TEXT_CHARS  # the shared text length limit from config.py


def prepare_text(text: str) -> str:  # take raw job text, return a cleaner, shorter version
    """Remove empty filler lines and extra whitespace, then cut to MAX_TEXT_CHARS."""  # docstring: what this function does
    lines = text.splitlines()  # split the text into a list of lines
    kept_lines = []  # an empty list; we'll add the lines we keep
    for line in lines:  # go through each line, one by one
        line = line.strip()  # remove spaces at the start and end of the line
        if line.endswith("Not Specified"):  # GulfTalent filler like "Gender Not Specified"
            continue  # skip it: it carries no information
        kept_lines.append(line)  # keep every other line (empty lines too, for now)
    text = "\n".join(kept_lines)  # glue the kept lines back together, one per line
    text = re.sub(r"[ \t]{2,}", " ", text)  # squeeze runs of 2+ spaces or tabs inside a line into one space
    text = re.sub(r"\n{3,}", "\n\n", text)  # squeeze 3+ new lines in a row into 2 (one empty line between blocks)
    text = text.strip()  # remove empty lines at the very start and end
    return text[:MAX_TEXT_CHARS]  # cut to the shared limit as a safety net and hand the text back