
import streamlit as st
import html
import re
from types import SimpleNamespace

from config import MAX_CHARS
from modules.entity_extractor import extract_entities
from modules.explanation import explain
from modules.extraction import extract_keywords, rank_sentences
from modules.preprocessing import clean_text, split_sentences


# -------- LOCAL FALLBACK FOR GEMINI 503 --------
def local_demo_analysis(text, keywords, key_sentences):
    entities = []
    seen = set()

    patterns = [
        ("DATE", r"\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},?\s+\d{4}\b"),
        ("MONEY", r"(?:₹|Rs\.?\s?|INR\s?)\d[\d,]*(?:\.\d+)?"),
        ("ORGANIZATION", r"\b[A-Z][A-Za-z&.-]*(?:\s+[A-Z][A-Za-z&.-]*){0,4}\s+(?:University|Institute|Corporation|Company|Technologies|Services|Ministry|Government|Ltd|Limited)\b"),
        ("LOCATION", r"\b(?:New Delhi|Bengaluru|Bangalore|Hyderabad|Mumbai|Chennai|Karnataka|India|United States|London|Paris)\b"),
        ("PERSON", r"\b(?:Prime Minister|President|Minister)\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2}\b"),
    ]

    for entity_type, pattern in patterns:
        for match in re.finditer(pattern, text):
            name = match.group(0).strip()
            key = (name.lower(), entity_type)

            if key not in seen:
                seen.add(key)
                entities.append(
                    SimpleNamespace(text=name, type=entity_type)
                )

    summary = " ".join(key_sentences[:3]) if key_sentences else text[:500]

    explanations = {
        entity.text: (
            f"Detected locally as a possible {entity.type.lower()} entity. "
            "This is a demo fallback because Gemini is unavailable."
        )
        for entity in entities
    }

    result = SimpleNamespace(
        summary=summary,
        explanations=explanations
    )

    return entities, result


# -------- PAGE CONFIG --------
st.set_page_config(
    page_title="News Intelligence",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)


# -------- DESIGN --------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

.stApp {
    background: #080e1c;
    color: #e8edff;
    font-family: Inter, sans-serif;
}

[data-testid="stSidebar"] {
    background: #101a30;
    border-right: 1px solid #263653;
}

[data-testid="stSidebar"] * {
    color: #dce6ff;
}

.block-container {
    max-width: 1400px;
    padding-top: 2rem;
}

.hero {
    padding: 25px 30px;
    border-radius: 17px;
    background: linear-gradient(115deg,#172c54,#292454,#111b35);
    border: 1px solid #34466e;
    margin-bottom: 25px;
}

.eyebrow {
    color: #9ab5ff;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 2px;
}

.hero h1 {
    color: white !important;
    font-size: 32px;
    margin: 8px 0;
}

.hero p {
    color: #b7c7e8;
    margin: 0;
}

.section {
    font-size: 19px;
    font-weight: 700;
    margin: 18px 0 12px;
}

.panel {
    background: #111d33;
    border: 1px solid #293c5c;
    border-radius: 14px;
    padding: 19px;
    margin-bottom: 14px;
}

.panel-title {
    color: #9fb5e9;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 1px;
    text-transform: uppercase;
    margin-bottom: 12px;
}

.metric {
    background: linear-gradient(145deg,#142544,#111b31);
    border: 1px solid #30466e;
    border-radius: 14px;
    padding: 18px;
}

.metric-label {
    color: #9aafd7;
    font-size: 12px;
}

.metric-value {
    color: white;
    font-size: 30px;
    font-weight: 800;
    margin-top: 5px;
}

.entity {
    display: inline-block;
    padding: 7px 12px;
    margin: 4px;
    border-radius: 8px;
    background: #202f55;
    border: 1px solid #526da9;
    color: #d4e0ff;
    font-size: 13px;
}

.keyword {
    display: inline-block;
    padding: 7px 11px;
    margin: 4px;
    border-radius: 20px;
    background: #29234f;
    border: 1px solid #6858a8;
    color: #ded4ff;
    font-size: 13px;
}

.sentence {
    background: #172640;
    border-left: 3px solid #7898ff;
    border-radius: 8px;
    padding: 13px 15px;
    margin: 9px 0;
    color: #dce7ff;
    line-height: 1.6;
}

div[data-testid="stTextArea"] textarea {
    background: #101d34;
    color: white;
    border: 1px solid #354a70;
    border-radius: 10px;
}

.stButton > button,
.stFormSubmitButton > button {
    background: linear-gradient(90deg,#526fff,#8756e9);
    color: white;
    border: 0;
    border-radius: 9px;
    font-weight: 700;
    min-height: 43px;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    color: white;
    border: 1px solid #b3c3ff;
}

.footer {
    text-align: center;
    color: #7285a9;
    font-size: 11px;
    padding: 30px 0 10px;
}
</style>
""", unsafe_allow_html=True)


# -------- SIDEBAR --------
with st.sidebar:
    st.markdown("## 🧠 News Intelligence")
    st.caption("AI-powered news analysis")
    st.divider()

    page = st.radio(
        "NAVIGATION",
        ["Dashboard", "About Project"]
    )

    st.divider()
    st.markdown("**SYSTEM STATUS**")
    st.markdown("🟢 Application ready")
    st.caption("NLP • Gemini • NER")


# -------- HEADER --------
st.markdown("""
<div class="hero">
    <div class="eyebrow">ARTIFICIAL INTELLIGENCE • NLP • GEMINI</div>
    <h1>News Intelligence Dashboard</h1>
    <p>Discover entities, extract important keywords and understand news articles with AI.</p>
</div>
""", unsafe_allow_html=True)


# -------- ABOUT PROJECT --------
if page == "About Project":

    st.markdown("## About News Intelligence")

    st.markdown("""
    <div class="panel">
        <div class="panel-title">PROJECT OVERVIEW</div>
        This project uses Natural Language Processing and AI to analyse
        news articles and identify important information.
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### Processing Pipeline")

    steps = [
        ("01", "Text preprocessing", "Clean and prepare the news article."),
        ("02", "Keyword extraction", "Identify important words using word counting."),
        ("03", "Key sentence ranking", "Select important sentences from the article."),
        ("04", "Named Entity Recognition", "Identify people, organisations and locations."),
        ("05", "Validation", "Validate the extracted entity information."),
        ("06", "AI explanation", "Generate explanations and an article summary.")
    ]

    for number, title, description in steps:
        st.markdown(f"""
        <div class="panel">
            <b style="color:#91aaff">{number} &nbsp; {title}</b>
            <p style="color:#b8c8e8;margin:6px 0 0">{description}</p>
        </div>
        """, unsafe_allow_html=True)


# -------- DASHBOARD --------
else:

    st.markdown(
        '<div class="section">📄 Analyse a News Article</div>',
        unsafe_allow_html=True
    )

    with st.form("article_form"):

        article = st.text_area(
            "Article content",
            height=165,
            max_chars=MAX_CHARS,
            placeholder="Paste your news article here..."
        )

        submitted = st.form_submit_button(
            "✨  Analyse Article",
            use_container_width=True
        )

    if submitted:

        text = clean_text(article)

        if not text:
            st.warning("Please paste an article first.")

        else:
            try:
                with st.spinner("Analysing article..."):

                    keywords = extract_keywords(text)

                    key_sentences = rank_sentences(
                        split_sentences(text), keywords
                    )

                    try:
                        entities = extract_entities(text)
                        result = explain(
                            entities, key_sentences, text
                        )
                        analysis_mode = "Gemini AI"

                    except Exception as gemini_error:

                        entities, result = local_demo_analysis(
                            text, keywords, key_sentences
                        )

                        analysis_mode = "Local demo fallback"

                        st.warning(
                            "Gemini is temporarily unavailable. "
                            "Showing local demo results instead. "
                            f"Details: {gemini_error}"
                        )

                st.session_state["analysis"] = {
                    "keywords": keywords,
                    "key_sentences": key_sentences,
                    "entities": entities,
                    "result": result,
                    "analysis_mode": analysis_mode
                }

                if analysis_mode == "Gemini AI":
                    st.success("Analysis completed successfully with Gemini AI.")
                else:
                    st.info("Analysis completed in local demo mode.")

            except Exception as error:
                st.error(f"Analysis failed: {error}")


    # -------- RESULTS --------
    data = st.session_state.get("analysis")

    if data:

        keywords = data["keywords"]
        key_sentences = data["key_sentences"]
        entities = data["entities"]
        result = data["result"]

        st.caption(
            "Analysis mode: " +
            data.get("analysis_mode", "Unknown")
        )

        st.markdown(
            '<div class="section">📊 Analysis Overview</div>',
            unsafe_allow_html=True
        )

        c1, c2, c3 = st.columns(3)

        metrics = [
            (c1, "ENTITIES DETECTED", len(entities)),
            (c2, "KEYWORDS EXTRACTED", len(keywords)),
            (c3, "IMPORTANT SENTENCES", len(key_sentences))
        ]

        for col, label, value in metrics:

            with col:
                st.markdown(f"""
                <div class="metric">
                    <div class="metric-label">{label}</div>
                    <div class="metric-value">{value}</div>
                </div>
                """, unsafe_allow_html=True)


        # SUMMARY
        st.markdown(
            '<div class="section">📝 AI Article Summary</div>',
            unsafe_allow_html=True
        )

        summary = html.escape(
            str(result.summary or "No summary available.")
        )

        st.markdown(f"""
        <div class="panel">
            <div class="panel-title">GENERATED SUMMARY</div>
            <div style="line-height:1.8;color:#e1eaff">
                {summary}
            </div>
        </div>
        """, unsafe_allow_html=True)


        # ENTITIES AND KEYWORDS
        left, right = st.columns(2)

        with left:

            st.markdown(
                '<div class="section">🔍 Named Entities</div>',
                unsafe_allow_html=True
            )

            if entities:

                for entity in entities:

                    name = html.escape(str(entity.text))
                    kind = html.escape(str(entity.type))

                    explanation = html.escape(
                        str(result.explanations.get(entity.text, ""))
                    )

                    st.markdown(f"""
                    <div class="panel">
                        <span class="entity">{name}</span>
                        <span style="color:#91a9d8;font-size:12px">
                            {kind}
                        </span>
                        <p style="color:#c2d1ec;line-height:1.6">
                            {explanation}
                        </p>
                    </div>
                    """, unsafe_allow_html=True)

            else:
                st.info("No entities found.")


        with right:

            st.markdown(
                '<div class="section">🏷️ Keywords</div>',
                unsafe_allow_html=True
            )

            keyword_tags = "".join(
                f'<span class="keyword">{html.escape(str(word))}</span>'
                for word in keywords
            )

            st.markdown(f"""
            <div class="panel">
                {keyword_tags if keyword_tags else "No keywords found."}
            </div>
            """, unsafe_allow_html=True)


            st.markdown(
                '<div class="section">📌 Key Sentences</div>',
                unsafe_allow_html=True
            )

            if key_sentences:

                for i, sentence in enumerate(key_sentences, 1):

                    safe = html.escape(str(sentence))

                    st.markdown(f"""
                    <div class="sentence">
                        <b>{i}.</b> {safe}
                    </div>
                    """, unsafe_allow_html=True)

            else:
                st.info("No key sentences found.")


    else:

        st.markdown("""
        <div class="panel" style="text-align:center;padding:35px">
            <div style="font-size:35px">📑</div>
            <h3 style="color:white">Your analysis will appear here</h3>
            <p style="color:#9fb1d5">
                Paste a news article above and click Analyse Article
                to explore the results.
            </p>
        </div>
        """, unsafe_allow_html=True)


# -------- FOOTER --------
st.markdown("""
<div class="footer">
    NEWS INTELLIGENCE DASHBOARD • AI-POWERED NLP
</div>
""", unsafe_allow_html=True)
