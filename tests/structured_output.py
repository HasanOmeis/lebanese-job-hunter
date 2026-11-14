# structured_output.py: make the LLM fill in a fixed "form" of job details from a job post

from pydantic import BaseModel, Field  # BaseModel = base for our form; Field = adds a description to each field
from src.llm import get_llm  # our function that builds the chosen LLM


class JobDetails(BaseModel):  # the form the LLM must fill in; each line below is one field
    job_title: str = Field(description="The job title, e.g. 'Junior ML Engineer'")  # text field for the role name
    company: str = Field(description="The company that is hiring")  # text field for the employer
    location: str = Field(description="City and country of the job, e.g. 'Beirut, Lebanon'")  # text field for where the job is
    work_mode: str = Field(description="One of: 'remote', 'on-site', 'hybrid'")  # text field limited by the description to 3 options
    skills: list[str] = Field(description="Technical skills the post asks for")  # list of short texts, one per skill
    years_experience: int | None = Field(  # a whole number, or None if the post doesn't mention it
        default=None,  # if the LLM finds nothing, use None
        description="Minimum years of experience required, if stated",  # tells the LLM what number to look for
    )  # end of the years_experience field


fake_post = (  # a made-up job post for testing; the brackets join the lines below into one text
    "Cedar Analytics is hiring a Junior Machine Learning Engineer in Beirut. "  # role, company and city
    "Hybrid work: 3 days in the office in Achrafieh, 2 days from home. "  # work mode
    "Requirements: Python, scikit-learn, SQL, and basic experience with Docker. "  # skills
    "Knowledge of LLMs or LangChain is a plus. "  # extra skills
    "At least 1 year of experience in data science or software engineering."  # years of experience
)  # end of the fake post


def main():  # the main job of this script
    llm = get_llm()  # create the chat model (Gemini for now)
    extractor = llm.with_structured_output(JobDetails)  # wrap it so answers come back as a JobDetails object
    prompt = "Extract the job details from this job post:\n\n" + fake_post  # instruction + post (\n = new line)
    job = extractor.invoke(prompt)  # send to the LLM and get back a filled-in JobDetails object
    print(job.model_dump_json(indent=2))  # print the object as neatly indented JSON
    print("Skills found:", len(job.skills))  # prove it's real data: len() counts the items in the skills list


if __name__ == "__main__":  # only true when this file is run directly
    main()  # run the main function