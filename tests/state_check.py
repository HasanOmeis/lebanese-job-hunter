from src.agent.state import AgentState, make_start_state, MAX_ROUNDS, MAX_NEW_JOBS_PER_ROUND  # import what we just wrote

profile = {"name": "Hasan", "target_role": "Machine Learning Engineer", "skills": ["python"]}  # tiny fake profile just for this check
state = make_start_state(profile)                 # build the starting state

print("Fields in state:", len(state))             # how many fields the starting state has
print("Fields in AgentState:", len(AgentState.__annotations__))  # how many fields the AgentState form declares
print("Same fields:", set(state) == set(AgentState.__annotations__))  # True if no field is missing or extra
print("Limits:", MAX_ROUNDS, "rounds,", MAX_NEW_JOBS_PER_ROUND, "new jobs per round")  # show the quota guard values
print("Log:", state["log"])                       # show the first log line