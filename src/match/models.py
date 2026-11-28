"""The user's job-hunting profile, used to score jobs."""  # file description

from pydantic import BaseModel, Field, field_validator  # Pydantic tools for a checked data form

from src.extract.skills import normalize_skills  # same skill cleaner used on job posts


class UserProfile(BaseModel):  # one form holding everything about the job seeker
    name: str = Field(description="The user's full name")  # used later in the cover letter
    target_role: str = Field(description="Job title the user wants, e.g. 'ML Engineer'")  # compared with job titles
    skills: list[str] = Field(default_factory=list, description="The user's skills")  # compared with job skills
    years_experience: float = Field(default=0, ge=0, description="Years of work experience")  # ge=0 means no negatives
    country: str = Field(default="Lebanon", description="Country the user lives in")  # checked against allowed_regions
    preferred_cities: list[str] = Field(default_factory=list, description="Cities for on-site work")  # e.g. Beirut
    remote_ok: bool = Field(default=True, description="Will the user take remote jobs?")  # remote preference
    onsite_ok: bool = Field(default=True, description="Will the user take on-site or hybrid jobs?")  # on-site preference
    full_time_only: bool = Field(default=True, description="Full-time jobs only?")  # employment preference

    @field_validator("skills")  # run this function every time skills are set
    @classmethod  # Pydantic validators must be class methods
    def clean_skills(cls, value: list[str]) -> list[str]:  # gets the raw skill list
        return normalize_skills(value)  # same names as job skills, so "sklearn" and "scikit-learn" match