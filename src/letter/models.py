# src/letter/models.py
# The form (shape) Gemini must fill in when it writes a cover letter.

from pydantic import BaseModel, Field  # BaseModel = a form class, Field = adds a description to each box


class CoverLetter(BaseModel):  # one cover letter = one filled-in form
    subject: str = Field(  # box 1: the subject line
        description="Short subject line, e.g. 'Application for Machine Learning Engineer at Aspire'"  # tells Gemini what goes here
    )  # end of the subject box
    greeting: str = Field(  # box 2: the opening line
        description="Greeting line, e.g. 'Dear Hiring Team at Aspire,'. Never invent a person's name."  # stops fake names like 'Dear Mr. Smith'
    )  # end of the greeting box
    paragraphs: list[str] = Field(  # box 3: the body, as a list of paragraph texts
        description="Exactly 3 paragraphs: 1) hook, 2) proof from real projects, 3) close",  # our 3-part letter shape
        min_length=3,  # Pydantic rejects fewer than 3 paragraphs
        max_length=3,  # Pydantic rejects more than 3 paragraphs
    )  # end of the paragraphs box
    closing: str = Field(  # box 4: the sign-off
        description="Sign-off line only, e.g. 'Best regards,'. Do not add a name."  # we add your name ourselves later
    )  # end of the closing box

    def body_word_count(self) -> int:  # counts the words in the 3 paragraphs only
        return sum(len(p.split()) for p in self.paragraphs)  # split each paragraph on spaces, then add the counts up