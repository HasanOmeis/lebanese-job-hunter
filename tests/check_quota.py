# check_quota.py: send one tiny request to the LLM and print the full error message if it fails

from src import config  # our settings, to show which model we're testing
from src.llm import get_llm  # our one place that builds the LLM

print(f"Model: {config.LLM_MODEL}")  # show which model the quota belongs to (each model has its own limits)

try:  # run the request; if it fails, jump to "except"
    answer = get_llm().invoke("Reply with the single word: OK")  # the smallest possible request
    print("Request worked ✅ Answer:", answer.content)  # no limit hit: the quota is fine right now
except Exception as error:  # the request failed
    print("Error type:", type(error).__name__)  # e.g. GoogleRateLimitError
    print("Full message:")  # label for the message below
    print(str(error)[:1500])  # the first 1500 characters of Google's message (it names the exact limit)