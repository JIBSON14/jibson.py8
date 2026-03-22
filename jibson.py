import streamlit as st
import json
import os
from datetime import datetime
from textblob import TextBlob
import random

st.set_page_config(page_title="Life Intelligence Interactive Simulator", layout="wide")
st.title("🧠 Life Intelligence System – Interactive Simulator")
st.caption("Dynamic AI Profiler with Adaptive Robert Greene Archetype Flow")

# ================= DATABASE =================
DB_FILE = "v10_profiles.json"
def load_db():
    if os.path.exists(DB_FILE):
        with open(DB_FILE,"r") as f:
            return json.load(f)
    return {}
def save_db(data):
    with open(DB_FILE,"w") as f:
        json.dump(data, f, indent=4)
db = load_db()

# ================= SESSION =================
if "chat_history" not in st.session_state: st.session_state.chat_history = []
if "traits" not in st.session_state: st.session_state.traits = []
if "risks" not in st.session_state: st.session_state.risks = []
if "patterns" not in st.session_state: st.session_state.patterns = []
if "temp_score" not in st.session_state: st.session_state.temp_score = 0
if "detected_archetype" not in st.session_state: st.session_state.detected_archetype = None
if "manual_archetype" not in st.session_state: st.session_state.manual_archetype = None
if "pending_questions" not in st.session_state: st.session_state.pending_questions = []

# ================= ROBERT GREENE ARCHETYPES =================
archetypes = {
    "Siren": ["Captivating", "Charm", "Mystery", "Attention"],
    "Charmer": ["Flattery", "Social", "Grace", "Ease"],
    "Ideal Lover": ["Desire", "Attentive", "Seductive", "Romantic"],
    "Rake": ["Bold", "Passion", "Pursuit", "Pleasure"],
    "Coquette": ["Tease", "Delay", "Withdraw", "Playful"],
    "Dandy": ["Confidence", "Non-conformity", "Unique", "Style"]
}

structured_followups = {
    "Siren": ["How does the person draw attention?", "Do they maintain mystery?", "Are they captivating?"],
    "Charmer": ["Do they use flattery?", "Are they socially graceful?", "Do they make others feel comfortable?"],
    "Ideal Lover": ["Do they appeal to desires?", "Are they attentive?", "Do they create romantic imagination?"],
    "Rake": ["Are they bold and passionate?", "Do they pursue pleasure?", "Do they act impulsively?"],
    "Coquette": ["Do they delay gratification?", "Do they tease or withdraw?", "Do they manipulate attention?"],
    "Dandy": ["Are they confident?", "Do they have a unique style?", "Do they avoid conformity?"]
}

# ================= CORE FUNCTIONS =================
def scoring_engine(text):
    text_lower = text.lower()
    score, traits, risks, patterns = 0, [], [], []

    # Positive traits
    for word, pts, trait in [("discipline",3,"Discipline"),("focused",2,"Focus"),
                             ("consistent",3,"Consistency"),("smart",2,"Intelligence"),
                             ("confident",2,"Confidence"),("leader",2,"Leadership")]:
        if word in text_lower: score+=pts; traits.append(trait)
    # Negative traits
    for word, pts, risk in [("lazy",-3,"Laziness"),("impulsive",-2,"Impulsiveness"),
                            ("anger",-2,"Emotional Instability"),("insecure",-2,"Insecurity"),
                            ("fearful",-2,"Fearfulness"),("procrastinate",-2,"Procrastination")]:
        if word in text_lower: score+=pts; risks.append(risk)
    # Patterns
    if "always" in text_lower: patterns.append("Strong Habit Loop"); score+=2
    if "sometimes" in text_lower: patterns.append("Inconsistency"); score-=1
    if "never" in text_lower: patterns.append("Avoidance Pattern"); score-=2
    # Sentiment
    sentiment = TextBlob(text).sentiment.polarity
    score += round(sentiment*2,2)
    return score, traits, risks, patterns

def generate_output(score, traits, risks, patterns):
    danger = "HIGH" if score < 0 else "MODERATE" if score < 5 else "LOW"
    rec = "Immediate intervention required!" if score<0 else "Monitor behavior." if score<5 else "Stable, low risk."
    return f"Score: {round(score,2)}\nTraits: {traits}\nRisks: {risks}\nPatterns: {patterns}\nDanger: {danger}\nRecommendation: {rec}"

# ================= ARCHETYPE DETECTION =================
def detect_archetype(text):
    text_lower = text.lower()
    archetype_scores = {}
    for arch, keywords in archetypes.items():
        score = sum(1 for kw in keywords if kw.lower() in text_lower)
        archetype_scores[arch] = score
    detected = max(archetype_scores, key=archetype_scores.get)
    return detected if archetype_scores[detected] > 0 else None

def next_question():
    if st.session_state.pending_questions:
        return st.session_state.pending_questions.pop(0)
    return None

# ================= UI =================
mode = st.selectbox("Select Mode", ["Normal Analysis","Deep Profile","Risk Detection"])
user_input = st.text_area("Describe person / situation")
consistency = st.slider("Consistency", 1, 10)

# Manual archetype selection
st.session_state.manual_archetype = st.selectbox("Optional: Select Archetype Manually", ["None"] + list(archetypes.keys()))

if st.button("🧠 Analyze & Continue") and user_input.strip():

    # Detect archetype
    detected = detect_archetype(user_input)
    st.session_state.detected_archetype = detected if detected else st.session_state.manual_archetype
    st.success(f"Current Archetype: {st.session_state.detected_archetype}")

    # Score the input
    base_score, traits, risks, patterns = scoring_engine(user_input)
    final_score = base_score * (consistency / 5)

    st.session_state.temp_score += final_score
    st.session_state.traits.extend(traits)
    st.session_state.risks.extend(risks)
    st.session_state.patterns.extend(patterns)

    # Add user message
    st.session_state.chat_history.append(("User", user_input))
    # AI response
    ai_msg = generate_output(st.session_state.temp_score, st.session_state.traits,
                             st.session_state.risks, st.session_state.patterns)
    st.session_state.chat_history.append(("AI", ai_msg))

    # Load follow-up questions dynamically
    if st.session_state.detected_archetype in structured_followups:
        st.session_state.pending_questions = structured_followups[st.session_state.detected_archetype].copy()

    # Ask next question
    q = next_question()
    if q:
        st.session_state.chat_history.append(("AI", q))

# Display conversation
st.subheader("💬 Conversation")
for role,msg in st.session_state.chat_history:
    st.markdown(f"**{role}:** {msg}")
st.divider()

# Save to DB
key = f"profile_{len(db)+1}"
db[key] = {
    "score": st.session_state.temp_score,
    "traits": st.session_state.traits,
    "risks": st.session_state.risks,
    "patterns": st.session_state.patterns,
    "detected_archetype": st.session_state.detected_archetype,
    "manual_archetype": st.session_state.manual_archetype,
    "pending_questions": st.session_state.pending_questions,
    "chat_history": st.session_state.chat_history,
    "mode": mode,
    "time": str(datetime.now())
}
save_db(db)

# ================= DATABASE =================
st.subheader("📂 Database")
if db:
    choice = st.selectbox("Select Profile", list(db.keys()))
    st.json(db[choice])
else:
    st.write("Empty database")