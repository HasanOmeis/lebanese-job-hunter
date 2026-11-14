# list_models.py: print every Gemini "flash" model this API key can use for chatting

from google import genai  # Google's official Gemini library (installed with langchain-google-genai)
from src import config  # our settings; importing it also loads the key from .env


def main():  # the main job of this script
    config.check_settings()  # stop with a clear message if the key is missing
    client = genai.Client(api_key=config.GOOGLE_API_KEY)  # connect to Gemini using our key
    for model in client.models.list():  # ask Google for every model, then go through them one by one
        actions = model.supported_actions or []  # what this model can do (empty list if Google gives nothing)
        if "generateContent" in actions and "flash" in model.name:  # keep only Flash models that can answer chat questions
            print(model.name)  # print the model's full name, e.g. models/gemini-...-flash


if __name__ == "__main__":  # only true when this file is run directly
    main()  # run the main function