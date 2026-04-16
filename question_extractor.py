
import re


def clean_text(text: str) -> str:
    text = text.replace("\n", " ").replace("\t", " ")
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"[^a-zA-Z0-9.,() ]", "", text)
    return text.strip()


def extract_exam_questions(text: str):
    text = text.replace("\n", " ")

    questions = []

    # -------- Pattern 1: Q1(a), 1(a), etc --------
    pattern1 = re.findall(
        r"(Q?\d+\([a-z]\))\s*(.*?)(?=Q?\d+\([a-z]\)|Q?\d+\s|SECTION|$)",
        text,
        re.IGNORECASE
    )

    for qid, content in pattern1:
        content = clean_text(content)

        if len(content) < 15:
            continue

        questions.append({
            "id": qid.upper(),
            "question": content
        })

    # -------- Pattern 2: Q2, Q3, 2., 3. --------
    pattern2 = re.findall(
        r"(Q?\d+)[\.\s]+(.*?)(?=Q?\d+[\.\s]|SECTION|$)",
        text,
        re.IGNORECASE
    )

    for qid, content in pattern2:
        content = clean_text(content)

        if len(content) < 20:
            continue

        qid = qid.upper()

        # Avoid duplicates (like Q1 already covered)
        if any(q["id"].startswith(qid) for q in questions):
            continue

        questions.append({
            "id": qid,
            "question": content
        })

    return questions

