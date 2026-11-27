# models.py: the one shared shape that every job search result must have

from pydantic import BaseModel, Field  # BaseModel = base for our form; Field = adds a description to each field


class JobResult(BaseModel):  # one job found by any source (Exa, Jobicy, or any we add later)
    title: str = Field(description="The job post's title, e.g. 'Machine Learning Engineer'")  # text field for the post title
    link: str = Field(description="URL of the original job post")  # text field for the web address, so we can credit and open it
    source: str = Field(description="Which search source found it, e.g. 'exa' or 'jobicy'")  # text field naming the source
    text: str = Field(default="", description="The job post's content, read on Day 3")  # post content; empty text if a source gives none