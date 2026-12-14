import io
import re
from collections import Counter

import pandas as pd
import streamlit as st


st.set_page_config(page_title="AI Text Indicator", page_icon="🔎", layout="wide")


def extract_docx_text(uploaded_file):
    from docx import Document

    document = Document(io.BytesIO(uploaded_file.getvalue()))
    return "\n".join(p.text for p in document.paragraphs if p.text.strip())


def extract_pdf_text(uploaded_file):
    from pypdf import PdfReader

    reader = PdfReader(io.BytesIO(uploaded_file.getvalue()))
    return "\n".join(page.extract_text() or "" for page in reader.pages).strip()


def tokenize(text):
    # Supports Latin and Arabic letters, numbers, and internal apostrophes.
    return re.findall(r"[\w\u0600-\u06FF]+(?:['’][\w\u0600-\u06FF]+)?", text.lower(), flags=re.UNICODE)


def split_sentences(text):
    parts = re.split(r"(?<=[.!?؟。؛])\s+|\n+", text.strip())
    return [p.strip() for p in parts if p.strip()]


def analyze_text(text):
    words = tokenize(text)
    sentences = split_sentences(text)
    if not words:
        return None

    counts = Counter(words)
    sentence_lengths = [len(tokenize(sentence)) for sentence in sentences] or [len(words)]
    unique_ratio = len(set(words)) / len(words)
    repeated_ratio = sum(v - 1 for v in counts.values() if v > 1) / len(words)
    mean_len = sum(sentence_lengths) / len(sentence_lengths)
    variance = sum((x - mean_len) ** 2 for x in sentence_lengths) / len(sentence_lengths)
    regularity = 1 / (1 + variance ** 0.5)
    punctuation = len(re.findall(r"[,;:!?؟،؛]", text)) / len(words)
    paragraphs = [p for p in re.split(r"\n\s*\n", text) if p.strip()]

    # This is a screening heuristic, not a validated authorship classifier.
    signals = {
        "Sentence-length regularity": min(1, regularity * 2.2),
        "Repeated wording": min(1, repeated_ratio * 5),
        "Low lexical variation": max(0, min(1, (0.62 - unique_ratio) * 3)),
        "Uniform punctuation": max(0, min(1, 1 - abs(punctuation - 0.12) * 5)),
    }
    score = round(100 * (0.35 * signals["Sentence-length regularity"] +
                        0.25 * signals["Repeated wording"] +
                        0.25 * signals["Low lexical variation"] +
                        0.15 * signals["Uniform punctuation"]))
    score = max(0, min(100, score))

    if score < 35:
        label = "More human-like patterns"
        color = "#198754"
    elif score < 65:
        label = "Mixed / inconclusive patterns"
        color = "#b58105"
    else:
        label = "More AI-like patterns"
        color = "#b02a37"

    return {
        "score": score,
        "label": label,
        "color": color,
        "words": len(words),
        "sentences": len(sentences),
        "paragraphs": len(paragraphs),
        "unique_ratio": unique_ratio,
        "mean_sentence_length": mean_len,
        "signals": signals,
    }


st.title("🔎 AI Text Indicator")
st.caption("An interpretable screening tool for linguistic patterns in English and Arabic text")

with st.sidebar:
    st.header("About this tool")
    st.write("This prototype measures stylistic patterns that may occur in AI-generated text. It does not identify an author and should not be used as sole evidence of academic misconduct.")
    st.info("For more reliable research use, calibrate the thresholds on a labeled dataset of human and AI texts from your own context.")

uploaded = st.file_uploader("Upload a text file (optional)", type=["txt", "docx", "pdf"])
default_text = ""
if uploaded:
    try:
        if uploaded.name.lower().endswith(".txt"):
            default_text = uploaded.getvalue().decode("utf-8")
        elif uploaded.name.lower().endswith(".pdf"):
            default_text = extract_pdf_text(uploaded)
        else:
            default_text = extract_docx_text(uploaded)
    except Exception as exc:
        st.error(f"Could not read the file: {exc}")

text = st.text_area("Paste text to analyze", value=default_text, height=280, placeholder="Paste at least 100 words for a more meaningful screening result...")

if st.button("Analyze text", type="primary"):
    if len(tokenize(text)) < 30:
        st.warning("Please provide at least 30 words. Results are more stable with 100+ words.")
    else:
        result = analyze_text(text)
        st.subheader("Screening result")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("AI-like pattern score", f"{result['score']}/100")
        c2.metric("Words", result["words"])
        c3.metric("Sentences", result["sentences"])
        c4.metric("Paragraphs", result["paragraphs"])
        st.markdown(f"### <span style='color:{result['color']}'>{result['label']}</span>", unsafe_allow_html=True)
        st.progress(result["score"] / 100)
        st.caption("The score reflects stylistic signals only; it is not a probability that AI wrote the text.")

        st.subheader("Interpretable signals")
        signal_df = pd.DataFrame({"Signal": list(result["signals"]), "Relative strength": list(result["signals"].values())})
        st.bar_chart(signal_df.set_index("Signal"))
        st.write(f"Average sentence length: **{result['mean_sentence_length']:.1f} words** · Unique-word ratio: **{result['unique_ratio']:.2f}**")

        report = pd.DataFrame([{
            "score": result["score"], "classification": result["label"], "words": result["words"],
            "sentences": result["sentences"], "paragraphs": result["paragraphs"],
            "unique_word_ratio": round(result["unique_ratio"], 3),
            "mean_sentence_length": round(result["mean_sentence_length"], 2),
        }])
        st.download_button("Download CSV report", report.to_csv(index=False), "ai_text_indicator_report.csv", "text/csv")
