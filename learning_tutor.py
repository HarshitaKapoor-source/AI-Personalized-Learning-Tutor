import importlib
import json
import os
import time
import uuid

import pandas as pd
import streamlit as st  
import chromadb 
from google import genai  
from google.genai import types  
from pypdf import PdfReader

MODEL = "gemini-3.5-flash-lite"
PROGRESS_FILE = "progress.json"
client = genai.Client()  # GEMINI_API_KEY env variable se key leta hai
db = chromadb.Client()
ss = st.session_state

st.set_page_config(page_title="AI Learning Tutor", layout="wide")


# ---------- helpers ----------
def ask(prompt, as_json=False):
    cfg = types.GenerateContentConfig(response_mime_type="application/json") if as_json else None
    r = client.models.generate_content(model=MODEL, contents=prompt, config=cfg)
    return json.loads(r.text) if as_json else r.text


def chunk(text, size=800, overlap=150):
    out, i = [], 0
    while i < len(text):
        out.append(text[i:i + size])
        i += size - overlap
    return out


def read_file(f):
    if f.name.lower().endswith(".pdf"):
        return "\n".join(p.extract_text() or "" for p in PdfReader(f).pages)
    return f.read().decode("utf-8", errors="ignore")


def retrieve(query, k=5):
    hits = ss.col.query(query_texts=[query], n_results=k)["documents"][0]
    return "\n---\n".join(hits)


# ---------- memory: progress saved in progress.json ----------
def load_progress():
    if os.path.exists(PROGRESS_FILE):
        with open(PROGRESS_FILE) as f:
            return json.load(f)
    return {"topics": {}, "log": []}


def record(topic, correct, total):
    p = load_progress()
    t = p["topics"].setdefault(topic, {"attempts": 0, "correct": 0})
    t["attempts"] += total
    t["correct"] += correct
    p["log"].append({"topic": topic, "score": round(100 * correct / total),
                     "time": time.strftime("%d-%b %H:%M")})
    with open(PROGRESS_FILE, "w") as f:
        json.dump(p, f, indent=2)


def accuracy(topic):
    t = load_progress()["topics"].get(topic)
    return t["correct"] / t["attempts"] if t and t["attempts"] else None


def weak_topics():
    return [t for t, v in load_progress()["topics"].items()
            if v["attempts"] and v["correct"] / v["attempts"] < 0.6]


# ---------- adaptive prompting ----------
def difficulty(topic):
    acc = accuracy(topic)
    if acc is None or acc < 0.8 and acc >= 0.5:
        return "medium"
    return "easy" if acc < 0.5 else "hard"


# ---------- sidebar: upload + ingest (RAG) ----------
files = st.sidebar.file_uploader("Study material (PDF/TXT)", type=["pdf", "txt"],
                                 accept_multiple_files=True)
sig = tuple(f.name for f in files)
if files and ss.get("sig") != sig:
    with st.spinner("Material process ho raha hai..."):
        text = "\n".join(read_file(f) for f in files)
        if not text.strip():
            st.sidebar.error("Text nahi mila (scanned PDF?)")
            st.stop()
        chunks = chunk(text)
        col = db.create_collection(str(uuid.uuid4()))
        for i in range(0, len(chunks), 500):
            part = chunks[i:i + 500]
            col.add(documents=part, ids=[str(j) for j in range(i, i + len(part))])
        ss.col = col
        ss.topics = ask("List the 8 main topics (2-4 words each) of this text as a JSON "
                        "list of strings. Text: " + text[:15000], True)
        ss.sig, ss.chat, ss.quiz = sig, [], None

st.title("AI Personalized Learning Tutor")
if "col" not in ss:
    st.info("Sidebar se study material upload karo.")
    st.stop()

t1, t2, t3, t4, t5 = st.tabs(["Explain", "Quiz", "Flashcards", "Teach-back", "Progress"])

# ---------- Explain ----------
with t1:
    level = st.selectbox("Level", ["Beginner", "Intermediate", "Advanced"])
    q = st.text_input("Kya samajhna hai?")
    if st.button("Explain") and q:
        history = "\n".join(f"Q: {a}\nA: {b}" for a, b in ss.chat[-3:])
        ss.chat.append((q, ask(
            f"You are a tutor. Level: {level}. Student is weak in: {weak_topics() or 'unknown'}; "
            f"add an extra example if the question relates to these. Use ONLY the context; "
            f"if the answer is not there, say so.\nContext:\n{retrieve(q)}\n"
            f"Previous chat:\n{history}\nQuestion: {q}")))
    for a, b in reversed(ss.chat):
        st.write(f"Q: {a}")
        st.write(b)

# ---------- Quiz ----------
with t2:
    topic = st.selectbox("Topic", ss.topics, key="quiz_topic")
    n = st.slider("Questions", 3, 10, 5)
    diff = difficulty(topic)
    st.caption(f"Adaptive difficulty: {diff}")
    if st.button("Generate quiz"):
        qs = ask(f"Create {n} multiple choice questions at {diff} difficulty on '{topic}' "
                 f"using only this context.\n{retrieve(topic, 6)}\n"
                 "Return a JSON list of objects with keys: question, options (4 strings), "
                 "answer_index (0-3), explanation.", True)
        ss.quiz = {"id": uuid.uuid4().hex[:6], "topic": topic, "qs": qs, "done": False}
    qz = ss.get("quiz")
    if qz:
        for i, x in enumerate(qz["qs"]):
            st.write(f"{i + 1}. {x['question']}")
            st.radio("answer", x["options"], index=None, key=f"q{qz['id']}_{i}",
                     label_visibility="collapsed", disabled=qz["done"])
        if not qz["done"] and st.button("Submit"):
            qz["score"] = sum(
                ss.get(f"q{qz['id']}_{i}") == x["options"][x["answer_index"]]
                for i, x in enumerate(qz["qs"]))
            qz["done"] = True
            record(qz["topic"], qz["score"], len(qz["qs"]))
            st.rerun()
        if qz["done"]:
            st.success(f"Score: {qz['score']}/{len(qz['qs'])}")
            for i, x in enumerate(qz["qs"]):
                st.write(f"{i + 1}. Sahi jawab: {x['options'][x['answer_index']]}. {x['explanation']}")

# ---------- Flashcards ----------
with t3:
    ftopic = st.selectbox("Topic", ss.topics, key="fc_topic")
    fn = st.slider("Cards", 3, 15, 6)
    if st.button("Generate flashcards"):
        ss.cards = ask(f"Create {fn} flashcards on '{ftopic}' from this context only.\n"
                       f"{retrieve(ftopic, 6)}\nReturn a JSON list of objects with keys: front, back.", True)
    for c in ss.get("cards", []):
        with st.expander(c["front"]):
            st.write(c["back"])

# ---------- Teach-back (LLM evaluation) ----------
with t4:
    ttopic = st.selectbox("Topic", ss.topics, key="tb_topic")
    mine = st.text_area("Is topic ko apne words mein samjhao")
    if st.button("Evaluate") and mine.strip():
        ev = ask(f"Grade a student's explanation of '{ttopic}' against this source.\n"
                 f"Source:\n{retrieve(ttopic, 6)}\nStudent: {mine}\n"
                 "Return JSON with keys: score (0-10), correct_points (list), missing (list), "
                 "misconceptions (list), feedback (string).", True)
        record(ttopic, ev["score"] / 10, 1)
        st.success(f"Score: {ev['score']}/10")
        st.write(ev["feedback"])
        st.write("Sahi points: " + "; ".join(ev["correct_points"]))
        st.write("Missing: " + "; ".join(ev["missing"]))
        st.write("Galat samajh: " + "; ".join(ev["misconceptions"]))

# ---------- Progress ----------
with t5:
    p = load_progress()
    if not p["topics"]:
        st.info("Abhi koi quiz ya teach-back nahi hua.")
    else:
        df = pd.DataFrame([{"topic": t, "attempts": round(v["attempts"], 1),
                            "accuracy %": round(100 * v["correct"] / v["attempts"])}
                           for t, v in p["topics"].items()])
        st.dataframe(df, use_container_width=True)
        st.bar_chart(df.set_index("topic")["accuracy %"])
        st.write("Weak topics: " + (", ".join(weak_topics()) or "koi nahi"))
        st.line_chart(pd.DataFrame(p["log"])["score"])
        if st.button("Study plan banao"):
            st.write(ask(f"Student accuracy by topic: {df.to_dict('records')}. "
                         "Give a short 5-step study plan focusing on weak topics."))
