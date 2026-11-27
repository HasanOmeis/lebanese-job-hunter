# exa_test.py: run one real Exa search and print the jobs it found

from src.search.exa_search import search_exa  # our function that searches the 4 job boards


def main():  # the main job of this script
    query = "machine learning engineer job Lebanon"  # what we're looking for
    jobs = search_exa(query, num_results=5)  # ask Exa for 5 results (small, to save search credit)
    print(f"Found {len(jobs)} jobs for: {query}\n")  # f-string fills in {…}; \n adds an empty line
    for number, job in enumerate(jobs, start=1):  # go through the jobs; enumerate counts them 1, 2, 3...
        print(f"{number}. {job.title}")  # the job's number and title
        print(f"   Link:   {job.link}")  # where the original post is
        print(f"   Source: {job.source}")  # which source found it
        print(f"   Text:   {job.text[:150]}...\n")  # only the first 150 characters of the post text


if __name__ == "__main__":  # only true when this file is run directly
    main()  # run the main function