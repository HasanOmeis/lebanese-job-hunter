# job_search_tool.py: wrap search_jobs() as a LangChain "tool" the agent can decide to call

from langchain_core.tools import tool  # @tool turns a normal Python function into a tool an LLM agent can use

from src.search.search_jobs import search_jobs  # our one search function (Exa + Jobicy, no duplicates)


@tool  # this line turns the function below into a tool; the agent reads its name, inputs and docstring
def job_search(role: str, location: str = "Lebanon", max_per_source: int = 5) -> list[dict]:  # the agent fills in these inputs
    """Search Lebanese and regional job boards (Bayt, HireLebanese, JobsForLebanon, GulfTalent)
    and remote jobs (Jobicy) for a job role.

    Args:
        role: the job title to search for, e.g. "machine learning engineer" or "data scientist".
        location: city or country for the local job boards, e.g. "Beirut" or "Lebanon".
        max_per_source: how many results to ask each source for (keep it small, 3 to 10).

    Returns a list of jobs, each with title, link, source and text.
    """  # this docstring is the tool's description: the agent reads it to know when and how to use the tool
    jobs = search_jobs(role, location=location, max_per_source=max_per_source)  # run the real search
    return [job.model_dump() for job in jobs]  # turn each JobResult into a plain dictionary, which an LLM can read as JSON