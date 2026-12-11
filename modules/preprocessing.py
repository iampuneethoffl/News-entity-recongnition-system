import re

import nltk


def clean_text(text):
    text = re.sub(r"<[^>]+>", " ", text)       # remove HTML tags
    text = re.sub(r"https?://\S+", " ", text)  # remove links
    return re.sub(r"\s+", " ", text).strip()


def split_sentences(text):
    try:
        return nltk.sent_tokenize(text)
    except LookupError:  # first run: download the sentence model
        nltk.download("punkt_tab", quiet=True)
        return nltk.sent_tokenize(text)
