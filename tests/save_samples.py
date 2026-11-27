# save_samples.py: run one real search through the agent tool and save the jobs to a file for Day 3

import json  # built-in module that turns Python data into JSON text and back
from pathlib import Path  # built-in tool for working with folders and file paths on any computer

from src.search.job_search_tool import job_search  # our agent tool (Exa + Jobicy, no duplicates)

OUTPUT_FILE = Path("data") / "sample_jobs.json"  # where to save: data\sample_jobs.json inside the project folder


def main():  # the main job of this script
    jobs = job_search.invoke(  # call the tool exactly the way the Day 5 agent will: one dictionary of inputs
        {"role": "machine learning engineer", "location": "Lebanon", "max_per_source": 8}  # up to 8 jobs from each source
    )  # end of the tool call
    OUTPUT_FILE.parent.mkdir(exist_ok=True)  # create the data folder; exist_ok=True means "no error if it's already there"
    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:  # open the file for writing; utf-8 keeps Arabic and emoji safe
        json.dump(jobs, file, indent=2, ensure_ascii=False)  # write the jobs as neat JSON; ensure_ascii=False keeps letters readable
    print(f"Saved {len(jobs)} jobs to {OUTPUT_FILE}")  # how many jobs were saved, and where
    for job in jobs:  # go through the saved jobs
        print(f"- [{job['source']}] {job['title']}")  # one short line per job: its source and title


if __name__ == "__main__":  # only true when this file is run directly
    main()  # run the main function