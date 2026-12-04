from langgraph.graph import StateGraph, START, END  # StateGraph = the flowchart builder; START/END = entry and exit points

from src.agent.state import AgentState            # the state form (with reducers for log and all_extracted)
from src.agent.planner import plan_node, replan_node  # nodes that ask Gemini for search phrases
from src.agent.nodes import search_node, extract_node, rank_node  # search, extract and rank nodes
from src.agent.routing import decide_next, finish_node  # the decide function and the final node
from src.agent.letter_node import letter_node     # the cover letter node (Day 6)


def build_graph(plan=None, search=None, replan=None, letter=None):  # build the flowchart; any of these 4 nodes can be swapped (for tests)
    graph = StateGraph(AgentState)                # empty flowchart that uses our state form

    graph.add_node("plan", plan or plan_node)     # box 1: first search phrases (real Gemini node unless a fake is passed)
    graph.add_node("search", search or search_node)  # box 2: search the job boards (real unless a fake is passed)
    graph.add_node("extract", extract_node)       # box 3: extract job details (Gemini, cached)
    graph.add_node("rank", rank_node)             # box 4: score and rank (plain Python)
    graph.add_node("replan", replan or replan_node)  # box 5: new phrases after a weak round (real unless a fake is passed)
    graph.add_node("finish", finish_node)         # box 6: write why the agent stopped
    graph.add_node("letter", letter or letter_node)  # box 7: cover letter for the top job (real Gemini node unless a fake is passed)

    graph.add_edge(START, "plan")                 # the run always starts at plan
    graph.add_edge("plan", "search")              # after planning, search
    graph.add_edge("search", "extract")           # after searching, extract
    graph.add_edge("extract", "rank")             # after extracting, rank
    graph.add_conditional_edges(                  # after ranking, DECIDE where to go
        "rank",                                   # the box this arrow leaves from
        decide_next,                              # the function that picks the next box
        {"replan": "replan", "finish": "finish"},  # answer from decide_next -> box to go to
    )
    graph.add_edge("replan", "search")            # after replanning, search again (this is the loop)
    graph.add_edge("finish", "letter")            # after finish, write the cover letter
    graph.add_edge("letter", END)                 # after the letter, the run ends

    return graph.compile()                        # check the flowchart and turn it into a runnable app