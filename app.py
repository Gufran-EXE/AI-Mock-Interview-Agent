"""
============================================================
                SmartHire AI Agent
                Streamlit Web UI
============================================================
Author       : Sudarshan Gokul Ahire
Date         : 10/05/2026

Description  :
Web-based interface for the AI Mock Interview Agent.
Same logic as main.py — just runs in the browser.
============================================================
"""

import streamlit as st
from questions import questions
from interview_agent import MockInterviewAgent
from report_generator import save_report

# ─────────────────────────────────────────────
# Page config — must be first Streamlit call
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="SmartHire AI Interview Agent",
    page_icon="🎯",
    layout="centered"
)

# ─────────────────────────────────────────────
# Custom CSS for better look
# ─────────────────────────────────────────────
st.markdown("""
<style>
    .main-header {
        text-align: center;
        padding: 1rem 0 0.5rem 0;
    }
    .main-header h1 {
        font-size: 2.2rem;
        font-weight: 700;
        color: #1f77b4;
    }
    .main-header p {
        color: #666;
        font-size: 0.95rem;
    }
    .question-card {
        background: #e8f0fe;
        border-left: 5px solid #1f77b4;
        border-radius: 8px;
        padding: 1rem 1.2rem;
        margin: 1rem 0;
        color: #0d0d0d !important;
    }
    .question-card p {
        color: #0d0d0d !important;
    }
    .score-badge {
        display: inline-block;
        padding: 0.3rem 0.9rem;
        border-radius: 20px;
        font-weight: 700;
        font-size: 1.1rem;
    }
    .eval-box {
        background: #f9f9f9;
        border: 1px solid #ddd;
        border-radius: 8px;
        padding: 1rem 1.2rem;
        margin-top: 0.5rem;
        color: #0d0d0d !important;
    }
    .stProgress > div > div {
        background-color: #1f77b4;
    }
    .footer {
        text-align: center;
        color: #999;
        font-size: 0.8rem;
        margin-top: 3rem;
        padding-top: 1rem;
        border-top: 1px solid #eee;
    }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# Helper: get unique topics from question bank
# ─────────────────────────────────────────────
def get_topics():
    topics = []
    for item in questions:
        if item["topic"] not in topics:
            topics.append(item["topic"])
    return topics


# ─────────────────────────────────────────────
# Helper: score color
# ─────────────────────────────────────────────
def score_color(score):
    if score >= 8:
        return "#28a745"   # green
    elif score >= 5:
        return "#fd7e14"   # orange
    else:
        return "#dc3545"   # red


# ─────────────────────────────────────────────
# Session state initialisation
# ─────────────────────────────────────────────
defaults = {
    "page": "home",          # home | interview | report
    "agent": None,
    "student_name": "",
    "selected_questions": [],
    "current_index": 0,
    "interview_done": False,
    "report_text": "",
    "report_file": "",
}
for key, val in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = val


# ═════════════════════════════════════════════
# PAGE 1 — HOME / SETUP
# ═════════════════════════════════════════════
def page_home():
    st.markdown("""
    <div class="main-header">
        <h1>🎯 SmartHire AI Interview Agent</h1>
        <p>Marvellous Infosystems · Powered by Llama3 (Local AI)</p>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    # Student name input
    name = st.text_input("👤 Enter your name", placeholder="e.g. Gufran Ansari")

    # Interview mode
    mode = st.radio(
        "📋 Select Interview Mode",
        ["Full Interview (all topics)", "Topic-wise Interview"],
        horizontal=True
    )

    selected_topic = None
    if mode == "Topic-wise Interview":
        topics = get_topics()
        selected_topic = st.selectbox("🗂 Choose a topic", topics)

    st.divider()

    if st.button("🚀 Start Interview", use_container_width=True, type="primary"):
        if not name.strip():
            st.error("Please enter your name to continue.")
            return

        # Build question list
        if mode == "Full Interview (all topics)":
            selected_qs = questions
        else:
            selected_qs = [q for q in questions if q["topic"] == selected_topic]

        # Initialise agent and state
        st.session_state.student_name      = name.strip()
        st.session_state.agent             = MockInterviewAgent(name.strip())
        st.session_state.selected_questions = selected_qs
        st.session_state.current_index     = 0
        st.session_state.interview_done    = False
        st.session_state.page              = "interview"
        st.rerun()

    st.markdown("""
    <div class="footer">
        SmartHire AI Agent · Author: Sudarshan Gokul Ahire · आम्ही Technical संस्कार करतो !!!
    </div>
    """, unsafe_allow_html=True)


# ═════════════════════════════════════════════
# PAGE 2 — INTERVIEW
# ═════════════════════════════════════════════
def page_interview():
    agent      = st.session_state.agent
    qs         = st.session_state.selected_questions
    idx        = st.session_state.current_index
    total      = len(qs)

    # ── Header ──
    st.markdown(f"### 🎯 Interview — {st.session_state.student_name}")

    # Progress bar
    progress = idx / total
    st.progress(progress, text=f"Question {idx + 1} of {total}")

    st.divider()

    # ── Current question ──
    item     = qs[idx]
    topic    = item["topic"]
    question = item["question"]

    st.markdown(f"""
    <div class="question-card">
        <p style="margin:0; color:#1a1a1a; font-size:0.9rem;">📌 Topic: <strong>{topic}</strong></p>
        <p style="margin:0.6rem 0 0 0; font-size:1.1rem; font-weight:700; color:#0d0d0d;">{question}</p>
    </div>
    """, unsafe_allow_html=True)

    # Answer text area
    answer = st.text_area(
        "✍️ Your Answer",
        height=160,
        placeholder="Type your answer here...",
        key=f"answer_{idx}"
    )

    col1, col2 = st.columns([1, 1])

    with col1:
        submit = st.button("📤 Submit Answer", use_container_width=True, type="primary")

    with col2:
        skip = st.button("⏭ Skip Question", use_container_width=True)

    # ── Handle skip ──
    if skip:
        final_answer = "Student skipped this question."
        with st.spinner("Evaluating skipped question..."):
            agent.evaluate_answer(topic, question, final_answer)
        _advance(total)
        return

    # ── Handle submit ──
    if submit:
        final_answer = answer.strip() if answer.strip() else "Student did not provide any answer."

        with st.spinner("🤖 Llama3 is evaluating your answer..."):
            evaluation = agent.evaluate_answer(topic, question, final_answer)

        score = agent.history[-1]["score"]
        color = score_color(score)

        st.divider()
        st.markdown("#### 📊 Evaluation Result")

        # Score badge
        st.markdown(f"""
        <p>Score: <span class="score-badge" style="background:{color}22; color:{color}; border:2px solid {color};">
            {score} / 10
        </span></p>
        """, unsafe_allow_html=True)

        # Score progress bar
        st.progress(score / 10)

        # Evaluation text
        st.markdown('<div class="eval-box">', unsafe_allow_html=True)
        st.markdown(evaluation)
        st.markdown('</div>', unsafe_allow_html=True)

        st.divider()

        col3, col4 = st.columns([1, 1])
        with col3:
            if idx < total - 1:
                if st.button("➡️ Next Question", use_container_width=True, type="primary"):
                    _advance(total)
                    return
            else:
                if st.button("📄 Generate Final Report", use_container_width=True, type="primary"):
                    _finish()
                    return
        with col4:
            if st.button("🏁 End Interview Now", use_container_width=True):
                _finish()
                return


def _advance(total):
    """Move to next question or finish."""
    st.session_state.current_index += 1
    if st.session_state.current_index >= total:
        _finish()
    else:
        st.rerun()


def _finish():
    """Generate report and go to report page."""
    agent = st.session_state.agent
    with st.spinner("Generating your final report..."):
        report = agent.generate_final_report()
        filename = save_report(st.session_state.student_name, report)
    st.session_state.report_text = report
    st.session_state.report_file = filename
    st.session_state.page = "report"
    st.rerun()


# ═════════════════════════════════════════════
# PAGE 3 — FINAL REPORT
# ═════════════════════════════════════════════
def page_report():
    agent   = st.session_state.agent
    name    = st.session_state.student_name
    report  = st.session_state.report_text
    fname   = st.session_state.report_file

    st.markdown(f"## 📄 Interview Report — {name}")
    st.divider()

    # ── Summary metrics ──
    total_q   = len(agent.history)
    total_s   = agent.total_score
    avg_score = total_s / total_q if total_q else 0
    color     = score_color(avg_score)

    col1, col2, col3 = st.columns(3)
    col1.metric("Questions Answered", total_q)
    col2.metric("Total Score", f"{total_s}/{total_q * 10}")
    col3.metric("Average Score", f"{avg_score:.1f}/10")

    # Overall performance label
    if avg_score >= 8:
        perf_label = "🏆 Excellent"
        perf_color = "#28a745"
    elif avg_score >= 6:
        perf_label = "👍 Good"
        perf_color = "#17a2b8"
    elif avg_score >= 4:
        perf_label = "📘 Average"
        perf_color = "#fd7e14"
    else:
        perf_label = "📖 Needs Improvement"
        perf_color = "#dc3545"

    st.markdown(f"""
    <div style="background:{perf_color}22; border:2px solid {perf_color};
                border-radius:10px; padding:0.8rem 1.2rem; margin:1rem 0;">
        <span style="color:{perf_color}; font-size:1.2rem; font-weight:700;">
            Overall Performance: {perf_label}
        </span>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    # ── Per-question breakdown ──
    st.markdown("### 📋 Question-wise Breakdown")
    for i, item in enumerate(agent.history, start=1):
        sc    = item["score"]
        col   = score_color(sc)
        with st.expander(f"Q{i} · {item['topic']} · Score: {sc}/10", expanded=False):
            st.markdown(f"**Question:** {item['question']}")
            st.markdown(f"**Your Answer:** {item['answer']}")
            st.progress(sc / 10)
            st.markdown("**LLM Evaluation:**")
            st.markdown(f'<div class="eval-box">{item["evaluation"]}</div>',
                        unsafe_allow_html=True)

    st.divider()

    # ── Download button ──
    st.download_button(
        label="⬇️ Download Report (.txt)",
        data=report,
        file_name=fname.split("/")[-1],
        mime="text/plain",
        use_container_width=True,
        type="primary"
    )

    st.caption(f"Report also saved locally at: `{fname}`")

    st.divider()

    # ── Restart ──
    if st.button("🔄 Start New Interview", use_container_width=True):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()

    st.markdown("""
    <div class="footer">
        SmartHire AI Agent · Marvellous Infosystems · आम्ही Technical संस्कार करतो !!!
    </div>
    """, unsafe_allow_html=True)


# ═════════════════════════════════════════════
# ROUTER — pick which page to render
# ═════════════════════════════════════════════
page = st.session_state.page

if page == "home":
    page_home()
elif page == "interview":
    page_interview()
elif page == "report":
    page_report()
