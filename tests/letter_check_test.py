# tests/letter_check_test.py
# Tests check_letter() and letter_to_text() on hand-made letters (0 Gemini requests).

from src.letter.models import CoverLetter  # the letter form
from src.letter.letter_tools import check_letter, letter_to_text  # what we're testing

job = {"company": "Namou Properties", "match": {"missing_skills": ["chatbots", "n8n"]}}  # fake job like the real top job

good = CoverLetter(  # a letter that should pass every check
    subject="Application for AI Engineer at Namou Properties",  # subject
    greeting="Dear Hiring Team at Namou Properties,",  # greeting with the company
    paragraphs=[  # 3 paragraphs, 152 words in total
        "I am applying for the AI Engineer role at Namou Properties. " * 4,  # 11 words x 4 = 44
        "In Lebanon Fire Radar I used Python to predict wildfire risk for 488 grid cells. " * 5,  # 15 words x 5 = 75 (has a number)
        "Thank you for your time. I would welcome a short call. " * 3,  # 11 words x 3 = 33
    ],  # end of paragraphs
    closing="Best regards,",  # sign-off
)  # end of the good letter

p1, p2, p3 = good.paragraphs  # unpack the 3 paragraphs to build bad versions

cases = {  # name → letter to check
    "good letter": good,  # expected: OK
    "too short": good.model_copy(update={"paragraphs": ["Hi.", "I know Python.", "Thanks."]}),  # word count + no number
    "missing skill (singular)": good.model_copy(update={"paragraphs": [p1, p2 + "I also built a chatbot.", p3]}),  # chatbot
    "placeholder + label": good.model_copy(update={"paragraphs": [p1, p2, p3 + "[Your Name] see my proof projects."]}),  # leftovers
    "cliché": good.model_copy(update={"paragraphs": [p1.replace("I am applying", "I am thrilled to apply"), p2, p3]}),  # banned word
}  # end of cases

for name, letter in cases.items():  # check each letter
    problems = check_letter(letter, job)  # run the checks
    print(f"{name}: {'OK' if not problems else problems}")  # show the result

other_job = {"company": "Aspire", "match": {"missing_skills": []}}  # a different company
print("wrong company:", check_letter(good, other_job))  # expected: Company 'Aspire' is not named

print()  # empty line
print(letter_to_text(good, "Hasan Omeis")[:200], "...")  # first 200 characters of the ready text