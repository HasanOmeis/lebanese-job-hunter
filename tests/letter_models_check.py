# tests/letter_models_check.py
# Checks the CoverLetter form without calling Gemini.

from pydantic import ValidationError  # the error Pydantic raises when data doesn't fit the form
from src.letter.models import CoverLetter  # the form we just made

good = CoverLetter(  # a hand-made letter that follows the rules
    subject="Application for AI Engineer at Namou",  # sample subject
    greeting="Dear Hiring Team at Namou,",  # sample greeting
    paragraphs=[  # exactly 3 paragraphs
        "Hook paragraph here.",  # paragraph 1 (3 words)
        "Proof paragraph with Python and scikit-learn.",  # paragraph 2 (6 words)
        "Thank you for your time.",  # paragraph 3 (5 words)
    ],  # end of the paragraphs list
    closing="Best regards,",  # sample sign-off
)  # end of the good letter
print("Good letter OK")  # only printed if Pydantic accepted it
print("Body words:", good.body_word_count())  # should print 14
print(good.model_dump())  # the letter as a plain dict

try:  # now try a broken letter
    CoverLetter(subject="x", greeting="Hi,", paragraphs=["only one"], closing="Bye")  # only 1 paragraph
    print("PROBLEM: 1-paragraph letter was accepted")  # should never be printed
except ValidationError as error:  # Pydantic refused it, as it should
    print("1-paragraph letter rejected OK:", error.error_count(), "error")  # expected: 1 error