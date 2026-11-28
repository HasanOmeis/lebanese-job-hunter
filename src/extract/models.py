from typing import Literal, Optional  # Literal = fixed list of allowed answers, Optional = value can be empty (None)
from pydantic import BaseModel, Field  # BaseModel builds the form, Field adds a description for each field


class ExtractedJob(BaseModel):  # the fields the LLM fills in from the job post text
    title: str = Field(description="Job title exactly as written in the post")  # e.g. "Senior Machine Learning Engineer"
    company: Optional[str] = Field(default=None, description="Hiring company name, or null if not stated")  # some posts hide the company
    location: Optional[str] = Field(default=None, description="City and/or country of the job, or null if not stated")  # e.g. "Beirut, Lebanon"
    work_type: Literal["remote", "on-site", "hybrid", "unknown"] = Field(description="Where the work is done; 'unknown' if not stated")  # only these 4 answers are allowed
    employment_type: Literal["full-time", "part-time", "contract", "internship", "unknown"] = Field(description="Type of contract; 'unknown' if not stated")  # only these 5 answers are allowed
    seniority: Literal["intern", "junior", "mid", "senior", "lead", "unknown"] = Field(description="Seniority level from the title or text; 'lead' covers staff, principal and lead")  # helps Day 4 match a beginner to the right level
    required_skills: list[str] = Field(default_factory=list, description="Skills, tools and technologies the post says are required")  # e.g. ["python", "pytorch"]; empty list if none found
    nice_to_have_skills: list[str] = Field(default_factory=list, description="Skills the post lists as a plus, preferred or bonus")  # kept apart from required skills so Day 4 can weigh them less
    min_years_experience: Optional[int] = Field(default=None, description="Minimum years of experience asked for, as a whole number, or null if not stated")  # "3+ years" becomes 3
    education: Optional[str] = Field(default=None, description="Degree or field of study asked for, or null if not stated")  # e.g. "Bachelor's in Computer Science"
    allowed_regions: list[str] = Field(default_factory=list, description="Countries or regions candidates must be in, if the post limits this; empty list if open to anywhere or not stated")  # e.g. ["Canada", "Ireland", "USA"] for the region-locked Jobicy jobs
    salary: Optional[str] = Field(default=None, description="Salary or pay range as written, or null if not stated or 'Not Specified'")  # kept as text because formats differ a lot
    summary: str = Field(description="Two-sentence summary of what the job is about, written from the post only")  # short description for the Streamlit page on Day 7


class JobPost(ExtractedJob):  # the full job: all ExtractedJob fields plus the two we already know from Day 2
    link: str  # the original job URL from the search result (never filled by the LLM)
    source: str  # where the job came from: "exa" or "jobicy" (never filled by the LLM)