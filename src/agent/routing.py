from typing import Literal                        # Literal = the value must be one of these exact strings


def decide_next(state: dict) -> Literal["replan", "finish"]:  # the conditional edge after rank: returns the next node's name
    if not state["need_more_search"]:             # enough good matches already
        return "finish"                           # stop
    if state["round"] >= state["max_rounds"]:     # round limit reached (quota guard)
        return "finish"                           # stop even without enough matches
    return "replan"                               # not enough matches and rounds are left: try new phrases


def finish_node(state: dict) -> dict:             # the LangGraph node: write why the agent stopped
    if not state["need_more_search"]:             # stopped because there were enough good matches
        why = f"enough good matches ({state['good_count']})"  # reason text
    else:                                         # stopped because of the round limit
        why = f"round limit reached ({state['round']}/{state['max_rounds']}) with {state['good_count']} good matches"  # reason text
    return {"log": [f"Finished: {why}. {len(state['top_jobs'])} top jobs ready."]}  # one final log line