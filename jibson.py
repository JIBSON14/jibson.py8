import streamlit as st
import json
import os
from datetime import datetime
from textblob import TextBlob
import random

st.set_page_config(page_title="Life Intelligence V6", layout="wide")
st.title("🧠 Life Intelligence System V6 (Smart AI)")

# ================= DATABASE =================
DB_FILE = "v10_profiles.json"

def load_db():
    if os.path.exists(DB_FILE):
        with open(DB_FILE, "r") as f:
            return json.load(f)
    return {}

def save_db(data):
    with open(DB_FILE, "w") as f:
        json.dump(data, f, indent=4)

db = load_db()

# ================= SESSION =================
for key in ["chat","score","traits","risks","patterns","archetype"]:
    if key not in st.session_state:
        st.session_state[key] = [] if key=="chat" else 0 if key=="score" else None

# ================= ARCHETYPES =================
archetypes = {
    "Siren": ["attention","mystery","charm"],
    "Charmer": ["friendly","social","calm"],
    "Ideal Lover": ["emotional","romantic","deep"],
    "Rake": ["bold","passion","impulsive"],
    "Coquette": ["tease","withdraw","delay"],
    "Dandy": ["unique","confidence","style"]
}

# ================= ANALYSIS =================
def analyze(text):
    t = text.lower()
    score = 0
    traits, risks, patterns = [], [], []

    if "confident" in t: score+=2; traits.append("Confidence")
    if "focused" in t: score+=2; traits.append("Focus")
    if "lazy" in t: score-=3; risks.append("Laziness")
    if "impulsive" in t: score-=2; risks.append("Impulsiveness")

    if "always" in t: score+=2; patterns.append("Repetitive Behavior")
    if "sometimes" in t: score-=1; patterns.append("Inconsistency")

    score += TextBlob(text).sentiment.polarity * 2

    return score, traits, risks, patterns

# ================= ARCHETYPE DETECTOR =================
def detect_archetype(text):
    t = text.lower()
    scores = {}
    for a, words in archetypes.items():
        scores[a] = sum([1 for w in words if w in t])
    return max(scores, key=scores.get)

# ================= SMART AI ENGINE =================
def generate_ai_response(archetype, score, traits, risks, patterns):

    response = ""

    # personality insight
    response += f"This person shows signs of {archetype} behavior.\n\n"

    # dynamic insight
    if "Impulsiveness" in risks:
        response += "They act on impulse, so control the pace of interaction.\n"

    if "Confidence" in traits:
        response += "They value strength, so do not appear weak.\n"

    # STRATEGY (REAL VALUE)
    response += "\n🎯 Strategy:\n"

    if archetype == "Siren":
        response += "- Be mysterious\n- Don’t reveal too much\n- Make them curious\n"

    elif archetype == "Charmer":
        response += "- Be friendly\n- Make them comfortable\n- Build trust slowly\n"

    elif archetype == "Rake":
        response += "- Match energy\n- Be bold but controlled\n- Avoid emotional weakness\n"

    # NEXT MESSAGE (POWERFUL FEATURE)
    response += "\n💬 What to say next:\n"

    suggestions = [
        "You seem interesting, I’d like to understand you more.",
        "You don’t look like everyone else here.",
        "There’s something different about you."
    ]

    response += random.choice(suggestions)

    return response

# ================= UI =================
user_input = st.text_input("Describe person or paste chat")

if st.button("Analyze"):

    if user_input.strip():

        st.session_state.chat.append(("You", user_input))

        sc, tr, rk, pt = analyze(user_input)

        st.session_state.score += sc
        st.session_state.traits = (st.session_state.traits or []) + tr
        st.session_state.risks = (st.session_state.risks or []) + rk
        st.session_state.patterns = (st.session_state.patterns or []) + pt

        arch = detect_archetype(user_input)
        st.session_state.archetype = arch

        ai = generate_ai_response(
            arch,
            st.session_state.score,
            st.session_state.traits,
            st.session_state.risks,
            st.session_state.patterns
        )

        st.session_state.chat.append(("AI", ai))

# ================= DISPLAY =================
st.subheader("💬 Conversation")
for role, msg in st.session_state.chat:
    st.write(f"**{role}:** {msg}")

# ================= SAVE =================
db[f"profile_{len(db)+1}"] = {
    "chat": st.session_state.chat,
    "score": st.session_state.score,
    "archetype": st.session_state.archetype,
    "time": str(datetime.now())
}
save_db(db)