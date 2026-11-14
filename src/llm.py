# llm.py: the ONLY place in the project that creates the LLM

from langchain.chat_models import init_chat_model  # LangChain function that builds a chat model for any provider
from src import config  # our settings file (provider, model name, temperature, key check)


def get_llm():  # every other file calls this to get the LLM, so swapping models happens only here and in .env
    """Create and return the chat model chosen in config / .env."""  # docstring: what this function does
    config.check_settings()  # stop early with a clear message if the API key is missing
    llm = init_chat_model(  # build the chat model object
        model=config.LLM_MODEL,  # which exact model, e.g. "gemini-3.8-flash"
        model_provider=config.LLM_PROVIDER,  # which company, e.g. "google_genai" (Gemini)
        temperature=config.LLM_TEMPERATURE,  # how random the answers are (0.2 = mostly predictable)
        timeout=30,  # give up on a single request after 30 seconds instead of waiting forever
        max_retries=1,  # retry a failed request only once (instead of 6 times) so errors show up quickly
    )  # the Gemini integration finds GOOGLE_API_KEY in the environment by itself
    return llm  # hand the ready-to-use model back to whoever called get_llm()