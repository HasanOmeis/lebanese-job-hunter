# first_call.py: send one question to the LLM and print the answer

from src.llm import get_llm  # our function that builds the chosen LLM (Gemini for now)


def main():  # the main job of this script
    llm = get_llm()  # create the chat model (also checks that the API key exists)
    question = "In one sentence, what does a machine learning engineer do?"  # the text we send to the model
    print("Question:", question)  # show the question in the terminal

    try:  # attempt the API call, which can fail for reasons outside our code
        response = llm.invoke(question)  # send the question to Gemini and wait for the reply
    except Exception as error:  # if anything goes wrong, store the error in a variable called error
        message = str(error)  # turn the error into text so we can search inside it
        if "429" in message or "RESOURCE_EXHAUSTED" in message or "quota" in message.lower():  # signs of the free-tier rate limit
            print("Rate limit reached. Wait a minute and run it again.")  # explain the fix
        elif "API_KEY_INVALID" in message or "API key not valid" in message:  # signs of a wrong key
            print("The API key is not valid. Copy it again from AI Studio into .env.")  # explain the fix
        elif "404" in message or "not found" in message.lower():  # signs of a wrong model name
            print("Model not found. Check LLM_MODEL in src/config.py or .env.")  # explain the fix
        else:  # any other error we didn't expect
            print("Unexpected error:", message)  # show the full error so we can read it
        return  # stop main() here, since there's no answer to print

    print("Answer:", response.text)  # .text pulls the answer's words out of the response object


if __name__ == "__main__":  # only true when this file is run directly
    main()  # run the main function