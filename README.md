# Named Entity Recognition for News

Paste a news article and get its entities, explanations, keywords and a summary.

## Run (Windows, VS Code terminal)
1. Open the news_ner folder in VS Code (File > Open Folder).
2. Terminal > New Terminal, then run one line at a time:

       python -m venv venv
       venv\Scripts\python -m pip install -r requirements.txt

3. Create a free key at https://aistudio.google.com. Create a file named `.env` with this line:

       GEMINI_API_KEY=your_own_key

4. Start the app:

       venv\Scripts\python -m streamlit run app.py

## Test
    venv\Scripts\python -m pytest

## How it works
Clean text (NLTK) > keywords and key sentences (word counting) > Gemini NER >
Pydantic validation > Gemini explanations and summary.