# extractor.py: read one job post and fill in the JobPost form with the LLM

import time  # built-in module; time.sleep() pauses the program for some seconds

from src.extract.models import ExtractedJob, JobPost  # ExtractedJob = what the LLM fills, JobPost = full job with link + source
from src.extract.prepare import prepare_text  # tidies the raw text before we send it
from src.extract.skills import clean_job_skills  # turns skill names into their standard form and removes duplicates
from src.llm import get_llm  # our one place that builds the LLM (easy model swap)
from src.search.models import JobResult  # the Day 2 search result shape (title, link, source, text)

MAX_ATTEMPTS = 3  # try each job up to 3 times before giving up on it
FIRST_WAIT_SECONDS = 5  # for normal errors: wait 5s after the first failure, then 10s (doubles each time)
RATE_LIMIT_WAIT_SECONDS = 60  # for rate-limit errors: wait a full minute so the free tier's per-minute counter resets

# The standing rules the LLM must follow for every job post (rules 4, 5, 8 and 11 updated after the Step 9 quality check)
SYSTEM_RULES = """You extract structured details from one job post.

Rules:
1. Use ONLY information written in the job post. Never guess or invent.
2. If something is not stated, use null for text/number fields, an empty list for list fields, and "unknown" for choice fields.
3. company: use the real employer named in the post text. Job boards sometimes show a placeholder like "Global Corporation" in the title; ignore it if the text names the real company.
4. required_skills: only technical skills, tools, languages, frameworks and methods that the requirements / qualifications / "must have" part of the post asks for. Write each as a short lowercase name, e.g. "python", "pytorch", "sql", "docker". No soft skills like "communication" or "teamwork". Keep this list focused: a typical post has 3 to 12 required skills.
5. nice_to_have_skills: skills the post calls a plus, preferred, bonus, nice to have or "familiarity with". Check every skill: if the post marks it with any of these words anywhere, it goes here and NOT in required_skills, even if it also appears elsewhere. Never repeat a skill that is already in required_skills.
6. seniority: use the title first, then the text. Staff, principal and lead all count as "lead". New grad and entry level count as "junior".
7. min_years_experience: the smallest number of years asked for, e.g. "3-5 years" becomes 3. null if not stated.
8. allowed_regions: fill it only if the post limits which countries or regions candidates must live or be eligible to work in. A line like "Location: Canada, USA (remote)" means ["Canada", "USA"]. The job's own office city or country (e.g. "join our team in Lebanon") is its location, NOT a region limit: leave allowed_regions empty for it.
9. summary: two short sentences on what the person will do, in your own words.
10. title: the job title only. Remove the company name, the city and job-board text like "at Quora", "| Jobs in Beirut" or "| Apply Now".
11. Tech stack sections: tools listed only as the company's stack or tools they use (e.g. "Stack: Python, Spark", "Our tech stack", "Tools we use", "What we work with") are NOT requirements. Put them in nice_to_have_skills, unless the requirements part also asks for them, in which case they go in required_skills."""


def extract_job(job: JobResult) -> JobPost:  # take one search result, return a filled-in JobPost
    """Send one job post to the LLM and return its details as a JobPost with cleaned skills."""  # docstring: what this function does
    llm = get_llm()  # create the chat model chosen in config / .env
    extractor = llm.with_structured_output(ExtractedJob)  # wrap it so the answer comes back as an ExtractedJob object
    post_text = prepare_text(job.text)  # tidy the text: remove filler lines and extra whitespace
    human_message = f"Job post title: {job.title}\n\nJob post text:\n{post_text}"  # the title can hold the location or level, so we send it too
    messages = [  # the conversation we send: rules first, then the post
        ("system", SYSTEM_RULES),  # the standing rules
        ("human", human_message),  # this job's title and text
    ]  # end of the messages list
    extracted = extractor.invoke(messages)  # send to the LLM and get back a filled-in ExtractedJob
    post = JobPost(**extracted.model_dump(), link=job.link, source=job.source)  # add link + source from the search result (never from the LLM)
    return clean_job_skills(post)  # standardize the skill names before handing the job back


def safe_extract_job(job: JobResult) -> JobPost | None:  # like extract_job(), but never crashes: returns None if every attempt fails
    """Try extract_job() up to MAX_ATTEMPTS times; wait a full minute on rate limits, shorter on other errors."""  # docstring: what this function does
    wait = FIRST_WAIT_SECONDS  # how long to wait after a normal failure
    for attempt in range(1, MAX_ATTEMPTS + 1):  # attempt = 1, 2, 3
        try:  # run the code below; if it raises an error, jump to "except"
            return extract_job(job)  # success: hand the JobPost back right away (this also ends the loop)
        except Exception as error:  # any error: timeout, 429 too many requests, 503 overloaded, bad answer...
            error_name = type(error).__name__  # the error's type as text, e.g. "GoogleRateLimitError"
            print(f"  ⚠️ Attempt {attempt}/{MAX_ATTEMPTS} failed for '{job.title[:50]}': {error_name}")  # say what went wrong
            if attempt < MAX_ATTEMPTS:  # there are attempts left
                if "RateLimit" in error_name:  # the free tier's per-minute limit was hit
                    sleep_for = RATE_LIMIT_WAIT_SECONDS  # wait a full minute so the counter resets
                else:  # any other error (short blips like GoogleAPIError)
                    sleep_for = wait  # use the short, doubling wait
                    wait *= 2  # double it for next time: 5 -> 10
                print(f"  Waiting {sleep_for}s before retrying...")  # say how long we'll wait
                time.sleep(sleep_for)  # pause before the next attempt
    print(f"  ❌ Gave up on '{job.title[:50]}' after {MAX_ATTEMPTS} attempts")  # every attempt failed
    return None  # None means "this job failed"; the caller skips it instead of crashing