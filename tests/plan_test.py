from src.agent.planner import clean_queries, fallback_queries, plan_node  # the pieces to check
from src.agent.state import make_start_state      # to build a real starting state

profile = {                                       # small test profile with skills from your CV projects
    "name": "Hasan",                              # name
    "target_role": "Machine Learning Engineer",   # target role
    "skills": ["python", "scikit-learn", "pandas", "langgraph", "streamlit", "docker"],  # a few of your skills
    "years_experience": 2,                        # years of experience
}

print("Clean test:", clean_queries(["  AI   Engineer ", "ai engineer", "", "Data Scientist"], used=["data scientist"]))  # expect ['ai engineer']
print("Fallback test:", fallback_queries(profile, used=["ai engineer"]))  # expect target role + others, without 'ai engineer'

state = make_start_state(profile)                 # starting state with this profile
result = plan_node(state)                         # run the plan node (1 Gemini request)
print("Queries:", result["queries"])              # the phrases the node chose
print("Log:", result["log"][0])                   # the log line it wrote