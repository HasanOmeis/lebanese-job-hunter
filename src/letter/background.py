# src/letter/background.py
# My real background, taken from my CV. The cover letter may ONLY use facts from here.

MY_BACKGROUND = {  # one dict that holds every fact the letter is allowed to use
    "name": "Hasan Omeis",  # added under the sign-off by our code, not by Gemini
    "headline": "Machine Learning Engineer building end-to-end ML pipelines, AI agents and RAG assistants",  # one-line summary from the CV
    "location": "Beirut, Lebanon",  # where I live
    "education": "Master's in Computer Engineering, Lebanese International University (LIU), Nabatieh, 2014-2020",  # my degree
    "experience": "Freelance Machine Learning Engineer on Upwork (remote), Jan 2023 - present",  # my work experience
    "languages": ["Arabic (native)", "English (fluent)"],  # spoken languages
    "projects": [  # my 4 portfolio projects, the "proof" for paragraph 2
        {  # project 1
            "name": "Lebanon Fire Radar",  # project name
            "type": "wildfire-risk prediction",  # what kind of project it is
            "skills": ["python", "pandas", "geopandas", "lightgbm", "mlflow", "optuna", "shap", "fastapi", "rest api", "docker", "streamlit", "feature engineering", "machine learning"],  # skills it proves (rest api: FastAPI service + NASA FIRMS/Open-Meteo APIs)
            "highlights": [  # real results, short
                "Daily-updated system predicting next-day wildfire risk for 488 grid cells across Lebanon from NASA FIRMS, Open-Meteo, MODIS and terrain data",  # what it does
                "LightGBM with walk-forward, spatial and space-time validation, tuned with Optuna and tracked in MLflow; ROC-AUC 0.878 on a locked 2024-2026 test",  # how it was built + result
                "SHAP explanations served through a FastAPI service in Docker, with a live Streamlit map",  # how it was shipped
            ],  # end of highlights
            "link": "https://lebanon-fire-radar.streamlit.app",  # live demo
        },  # end of project 1
        {  # project 2
            "name": "Multi-Category Sales Forecasting Pipeline",  # project name
            "type": "time-series forecasting",  # what kind of project it is
            "skills": ["python", "pandas", "lightgbm", "statsmodels", "sarima", "mlflow", "optuna", "fastapi", "rest api", "pytest", "docker", "streamlit", "time series", "machine learning"],  # skills it proves (rest api: forecasts served through FastAPI)
            "highlights": [  # real results, short
                "Forecasts weekly sales for 9 product sub-categories up to 26 weeks ahead from 209 weeks of retail data",  # what it does
                "5-fold walk-forward validation comparing a global LightGBM model against baselines and SARIMA, tuned with Optuna and tracked in MLflow",  # how it was built
                "Served through a FastAPI API with pytest tests, Docker and a Streamlit dashboard",  # how it was shipped
            ],  # end of highlights
            "link": "",  # no public link yet
        },  # end of project 2
        {  # project 3
            "name": "Lebanese Job Hunter Agent",  # this very project
            "type": "AI agent",  # what kind of project it is
            "skills": ["python", "langgraph", "langchain", "gemini", "llm", "ai agents", "prompt engineering", "streamlit"],  # skills it proves
            "highlights": [  # real results, short
                "LangGraph agent that plans job searches, extracts job details with Gemini, scores matches and searches again when results are thin",  # what it does
                "Drafts a tailored cover letter for the top match",  # the part we are building today
            ],  # end of highlights
            "link": "https://github.com/HasanOmeis/lebanese-job-hunter",  # GitHub repo
        },  # end of project 3
        {  # project 4
            "name": "Lebanese Paperwork Guide",  # project name
            "type": "RAG assistant",  # what kind of project it is
            "skills": ["python", "langchain", "langgraph", "chromadb", "embeddings", "rag", "gemini", "streamlit"],  # skills it proves
            "highlights": [  # real results, short
                "Answers questions on Lebanese official procedures with steps, documents, fees and cited sources",  # what it does
                "Ingestion pipeline for Arabic and English documents: loading, chunking, embedding and storage in ChromaDB",  # how it was built
                "Agentic RAG with LangGraph that declines when sources lack the answer",  # the smart part
            ],  # end of highlights
            "link": "",  # no public link yet
        },  # end of project 4
    ],  # end of projects list
}  # end of MY_BACKGROUND