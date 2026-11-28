# config.py: every setting for the project lives here, in one place

import os  # built-in module that lets Python read environment variables
from dotenv import load_dotenv  # function from python-dotenv that reads the .env file

load_dotenv()  # read .env and load each NAME=value line as an environment variable

# Which company's model to use; "google_genai" is LangChain's name for Gemini
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "google_genai")  # use .env's value if set, otherwise Gemini

# Which exact model to use from that provider
LLM_MODEL = os.getenv("LLM_MODEL", "gemini-3.5-flash")  # stable Gemini Flash model (worked on the free tier when 3.8 was overloaded)

# How random the answers are (0 = predictable, 1 = creative)
LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.2"))  # float() turns the text "0.2" into the number 0.2

# How many seconds to wait for one LLM answer before giving up
LLM_TIMEOUT = int(os.getenv("LLM_TIMEOUT", "90"))  # 90s: long job posts took ~27s, so this leaves plenty of room; int() turns "90" into 90

# The Gemini key from .env (None if it's missing)
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")  # no default value: a key must come from .env, never from code

# The Exa search key from .env (None if it's missing)
EXA_API_KEY = os.getenv("EXA_API_KEY")  # no default value: like the Gemini key, it must come from .env

# Longest job text we keep per post, shared by Exa and Jobicy
MAX_TEXT_CHARS = 8000  # enough to include the skills/requirements section of long posts


def check_settings():  # a function we'll call before running the project, to catch setup mistakes early
    """Stop with a clear message if a required key is missing."""  # docstring: a short note on what the function does
    if LLM_PROVIDER == "google_genai" and not GOOGLE_API_KEY:  # using Gemini but no key was found
        raise ValueError(  # stop the program with an error
            "GOOGLE_API_KEY is missing. Add it to the .env file in the project folder."  # message explaining the fix
        )  # end of the error
    if not EXA_API_KEY:  # the job search needs Exa, so this key is required whatever LLM we use
        raise ValueError(  # stop the program with an error
            "EXA_API_KEY is missing. Add it to the .env file in the project folder."  # message explaining the fix
        )  # end of the error