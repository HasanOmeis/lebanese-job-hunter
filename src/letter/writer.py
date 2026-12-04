# src/letter/writer.py
# Asks Gemini to write one cover letter from the fact sheet, as a CoverLetter form.

from langchain_core.messages import SystemMessage, HumanMessage  # the two message types we send
from src.llm import get_llm  # our swappable model (Day 1)
from src.letter.models import CoverLetter  # the form Gemini must fill
from src.letter.context import context_to_text  # turns the context into the fact sheet

WORD_TARGET = 180  # body length chosen in Step 1

SYSTEM_RULES = f"""You write short cover letters for a job applicant.
Follow every rule:
1. Use ONLY facts written in the fact sheet. Never invent years of experience, employers, job titles, numbers, results, awards, people's names or company details.
2. The JOB section describes the job, NOT the applicant. Never turn job duties into claims about the applicant. Example: if the job mentions workflows or chatbots, do not say the applicant builds or can build them unless a PROOF PROJECTS line says so.
3. Mention a skill or technology only if it appears under MATCHED SKILLS or inside the PROOF PROJECTS lines. Do not use synonyms or near-words for other skills either (for example, do not say "assistants" or "bots" when chatbots is not listed).
4. Body = exactly 3 paragraphs, about {WORD_TARGET} words in total (between {WORD_TARGET - 20} and {WORD_TARGET + 20}):
   - Paragraph 1 (hook): name the job title and the company, and say in one sentence why the applicant fits, based only on APPLICANT and PROOF PROJECTS facts.
   - Paragraph 2 (proof): connect 2-3 matched skills to the proof projects. Include at least one concrete number or result copied exactly from a project line.
   - Paragraph 3 (close): thank them briefly and ask for a short call or interview. Keep it to 2 sentences.
5. Greeting: "Dear Hiring Team at <company>," using the company from the fact sheet. Never use a person's name.
6. Tone: professional and warm. Write in natural, simple English, the way a real person writes an email.
7. Avoid clichés and stiff words: no "I am writing to express", "passionate", "perfect fit", "dynamic", "synergy", "hit the ground running", "thrilled", "aligns", "utilize", "leverage", "furthermore", "effectively", "seamlessly".
8. No placeholders or brackets like [Your Name]. Do not put the applicant's name, email or phone in the closing.
9. Skills in the fact sheet are written in lowercase. In the letter, write every technology with its normal spelling and capitals (for example: Python, LLMs, AI agents, REST APIs, FastAPI, LangGraph, Docker), and fit it naturally into the sentence instead of copying the list.
10. Never mention the fact sheet or its section names in the letter (do not write "fact sheet", "matched skills", "proof projects" or "applicant").
11. Plain text only: no bullet points, no markdown, no emojis."""  # the fixed rules, filled with the word target


def write_letter(context):  # writes one cover letter for one job context
    llm = get_llm()  # get the current model (Gemini today)
    writer = llm.with_structured_output(CoverLetter)  # make it return a CoverLetter form
    fact_sheet = context_to_text(context)  # the plain-text facts for this job
    messages = [  # the two messages we send
        SystemMessage(content=SYSTEM_RULES),  # the fixed rules
        HumanMessage(content=f"Write the cover letter using only this fact sheet:\n\n{fact_sheet}"),  # this job's facts
    ]  # end of messages
    return writer.invoke(messages)  # 1 Gemini request → a CoverLetter