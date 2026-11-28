"""Check that UserProfile builds and cleans skill names."""  # file description

from src.match.models import UserProfile  # the new profile form

me = UserProfile(  # build a sample profile
    name="Hasan Omeis",  # your name
    target_role="ML Engineer",  # the role you're hunting for
    skills=["python", "Pandas", "scikit-learn", "sklearn", "SQL", "Machine Learning", "LangGraph"],  # messy on purpose
    years_experience=3,  # change this to your real number
    country="Lebanon",  # where you live
    preferred_cities=["Beirut"],  # on-site city you'd accept
)  # end of profile

print(me.model_dump_json(indent=2))  # show the whole profile as neat JSON
print("Skill count:", len(me.skills))  # duplicates should be merged