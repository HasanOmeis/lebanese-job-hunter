# jobicy_test.py: fetch real remote jobs from Jobicy and print them

from src.search.jobicy_search import search_jobicy  # our function that calls the Jobicy API


def main():  # the main job of this script
    for keyword in ["machine learning", "data scientist"]:  # try two keywords, one after the other
        jobs = search_jobicy(keyword, count=5)  # ask for 5 jobs per keyword (Jobicy asks for only a few calls a day)
        print(f"Found {len(jobs)} remote jobs for: {keyword}\n")  # how many came back; \n adds an empty line
        for number, job in enumerate(jobs, start=1):  # go through the jobs; enumerate counts them 1, 2, 3...
            print(f"{number}. {job.title}")  # the job's number and title
            print(f"   Link:   {job.link}")  # the original Jobicy post
            print(f"   Source: {job.source}")  # should say "jobicy"
            print(f"   Text:   {job.text[:150]}...\n")  # only the first 150 characters of the post text
    print("Remote jobs provided by Jobicy (https://jobicy.com)")  # credit Jobicy, as its API notice asks


if __name__ == "__main__":  # only true when this file is run directly
    main()  # run the main function