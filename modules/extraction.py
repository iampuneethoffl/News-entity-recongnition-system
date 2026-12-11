import re
from collections import Counter

from config import TOP_KEYWORDS, TOP_SENTENCES

COMMON_WORDS = set(
    "the a an and or but of to in on at for from with by is are was were be been "
    "has have had will would can could it its this that these those he she they "
    "his her their as said says also after before about into over not new".split()
)


def extract_keywords(text):
    words = re.findall(r"[A-Za-z]{3,}", text)
    useful = [w for w in words if w.lower() not in COMMON_WORDS]
    return [word for word, count in Counter(useful).most_common(TOP_KEYWORDS)]


def rank_sentences(sentences, keywords):
    def score(sentence):
        return sum(k.lower() in sentence.lower() for k in keywords)

    best = sorted(sentences, key=score, reverse=True)[:TOP_SENTENCES]
    return [s for s in sentences if s in best]  # keep article order