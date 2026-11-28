from src.extract.models import ExtractedJob, JobPost  # import the two forms we just made

extracted = ExtractedJob(  # make a fake extracted job by hand, as the LLM would
    title="Machine Learning Engineer",  # job title
    company="Example Co",  # company name
    work_type="remote",  # one of the allowed work types
    employment_type="full-time",  # one of the allowed contract types
    seniority="junior",  # one of the allowed levels
    required_skills=["python", "scikit-learn"],  # a short skills list
    summary="Build ML models. Ship them to production.",  # a short summary
)  # fields we skipped get their default (None or empty list)

job = JobPost(**extracted.model_dump(), link="https://example.com/job/1", source="exa")  # copy all extracted fields and add link + source

print(job.model_dump_json(indent=2))  # print the full job as neat JSON

try:  # check that Literal really blocks wrong answers
    ExtractedJob(title="Test", work_type="WFH", employment_type="full-time", seniority="mid", summary="x")  # "WFH" is not an allowed work type
except Exception as error:  # Pydantic should raise an error here
    print("\nBlocked as expected:", type(error).__name__)  # prints the error type, ValidationError