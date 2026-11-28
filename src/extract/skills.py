# skills.py: turn different spellings of the same skill into one standard name

import re  # built-in module for regular expressions (text patterns)

from src.extract.models import JobPost  # the full job form, so we can clean a whole job's skills

# Other name -> standard name (all lowercase); add new pairs here whenever you spot a duplicate
SKILL_ALIASES = {  # a dictionary: the key is the other name, the value is the standard name
    "sklearn": "scikit-learn",  # common short name
    "scikit learn": "scikit-learn",  # written without the dash
    "torch": "pytorch",  # PyTorch's import name
    "tf": "tensorflow",  # common short name
    "llms": "llm",  # plural -> singular
    "large language models": "llm",  # full name -> short name
    "large language model": "llm",  # singular full name -> short name
    "genai": "generative ai",  # short name
    "gen ai": "generative ai",  # short name with a space
    "retrieval augmented generation": "rag",  # full name -> short name
    "retrieval-augmented generation": "rag",  # full name with a dash -> short name
    "natural language processing": "nlp",  # full name -> short name
    "ml": "machine learning",  # short name -> full name
    "dl": "deep learning",  # short name -> full name
    "rest apis": "rest api",  # plural -> singular
    "restful api": "rest api",  # another common spelling
    "restful apis": "rest api",  # plural of the other spelling
    "sagemaker": "aws sagemaker",  # always write it with the cloud name, like the other AWS tools
    "postgres": "postgresql",  # short name -> full name
    "k8s": "kubernetes",  # short name -> full name
    "js": "javascript",  # short name -> full name
    "ts": "typescript",  # short name -> full name
    "nodejs": "node.js",  # without the dot -> with the dot
    "node": "node.js",  # short name -> full name
    "golang": "go",  # another name for Go
    "huggingface": "hugging face",  # without the space -> with the space
    "ci cd": "ci/cd",  # written with a space -> with a slash
    "cicd": "ci/cd",  # written together -> with a slash
    "github action": "github actions",  # singular -> the official plural name
    "container": "docker",  # general word for what Docker makes -> the tool name
    "containers": "docker",  # plural of the general word -> the tool name
    "containerization": "docker",  # the practice of using containers -> the tool name
}  # end of the dictionary


def normalize_skill(skill: str) -> str:  # clean one skill name and return its standard form
    """Lowercase, trim and tidy one skill, then swap it for its standard name if it has one."""  # docstring: what this function does
    skill = skill.lower().strip()  # lowercase it and remove spaces at the start and end
    skill = skill.strip(".,;:")  # remove stray punctuation at the start and end, e.g. "python," -> "python"
    skill = re.sub(r"\s+", " ", skill)  # squeeze runs of spaces into one space
    return SKILL_ALIASES.get(skill, skill)  # .get() returns the standard name if the skill is in the dictionary, otherwise the skill itself


def normalize_skills(skills: list[str]) -> list[str]:  # clean a whole list of skills and remove duplicates
    """Normalize every skill in the list and drop repeats, keeping the original order."""  # docstring: what this function does
    cleaned = []  # the cleaned skills, in order
    for skill in skills:  # go through each skill, one by one
        name = normalize_skill(skill)  # clean this skill
        if name and name not in cleaned:  # skip empty names and names we already have
            cleaned.append(name)  # keep it
    return cleaned  # hand the cleaned list back


def clean_job_skills(post: JobPost) -> JobPost:  # clean both skill lists of one job
    """Normalize required and nice-to-have skills; a skill that is required is removed from nice-to-have."""  # docstring: what this function does
    required = normalize_skills(post.required_skills)  # clean the required skills
    nice = [s for s in normalize_skills(post.nice_to_have_skills) if s not in required]  # clean the nice-to-have skills, dropping any already required
    return post.model_copy(update={"required_skills": required, "nice_to_have_skills": nice})  # a copy of the job with the two cleaned lists (the original is unchanged)