import json                                       # to read the Day 3 extracted jobs

from src.extract.extract_step import load_cache, save_cache  # read and write data/extract_cache.json

with open("data/extracted_jobs.json", encoding="utf-8") as f:  # the 14 jobs extracted on Day 3
    jobs = json.load(f)                           # list of extracted job dicts (each has a "link")

cache = load_cache()                              # what the cache already holds
before = len(cache)                               # how many entries before seeding
for job in jobs:                                  # go through each extracted job
    if job["link"] not in cache:                  # only add jobs the cache doesn't have yet (keep newer entries)
        cache[job["link"]] = job                  # store it under its link, like extract_for_agent does
save_cache(cache)                                 # write the cache back to disk
print(f"Cache: {before} -> {len(cache)} entries ({len(cache) - before} added, 0 Gemini requests)")  # show what changed