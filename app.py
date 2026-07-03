import os
import sys
import cv2
import numpy as np
import streamlit as st

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from modules.ocr import HandwritingOCR
from modules.solver import ProblemSolver

st.set_page_config(page_title="AI Problem Solver", page_icon="🧠", layout="centered")

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    * { font-family: 'Inter', sans-serif; }
    .stApp { background: #f9fafb; }
    .chat-container {
        max-width: 768px;
        margin: 0 auto;
        padding: 0 1rem;
    }
    .msg-user {
        background: #e8f0fe;
        color: #1a1a2e;
        padding: 14px 18px;
        border-radius: 20px 20px 4px 20px;
        margin: 8px 0 16px auto;
        max-width: 88%;
        font-size: 15px;
        line-height: 1.5;
        box-shadow: 0 1px 2px rgba(0,0,0,0.05);
        word-wrap: break-word;
    }
    .msg-assistant {
        background: white;
        color: #1a1a2e;
        padding: 18px 20px;
        border-radius: 20px 20px 20px 4px;
        margin: 8px auto 16px 0;
        max-width: 94%;
        font-size: 15px;
        line-height: 1.6;
        box-shadow: 0 1px 3px rgba(0,0,0,0.08);
        word-wrap: break-word;
        border: 1px solid #e5e7eb;
    }
    .badge {
        display: inline-block;
        padding: 3px 12px;
        border-radius: 100px;
        font-size: 12px;
        font-weight: 600;
        letter-spacing: 0.3px;
        margin-bottom: 10px;
    }
    .badge-math { background: #dbeafe; color: #1d4ed8; }
    .badge-physics { background: #dcfce7; color: #15803d; }
    .badge-chemistry { background: #fce7f3; color: #be185d; }
    .badge-unknown { background: #f3f4f6; color: #6b7280; }
    .solution-step {
        border-left: 3px solid #6366f1;
        padding: 8px 0 8px 14px;
        margin: 8px 0;
        background: #f8f9ff;
        border-radius: 0 8px 8px 0;
        font-size: 14px;
    }
    .solution-step strong {
        color: #4338ca;
    }
    .answer-box {
        background: linear-gradient(135deg, #667eea22, #764ba222);
        border: 1px solid #667eea44;
        border-radius: 12px;
        padding: 14px 18px;
        margin: 12px 0;
        font-weight: 600;
        font-size: 16px;
    }
    .input-area {
        position: fixed;
        bottom: 0;
        left: 0;
        right: 0;
        background: white;
        border-top: 1px solid #e5e7eb;
        padding: 12px 1rem;
        z-index: 100;
    }
    .input-area .stTextInput, .input-area .stTextArea {
        max-width: 768px;
        margin: 0 auto;
    }
    .input-area .stButton {
        max-width: 768px;
        margin: 8px auto 0;
    }
    .block-container { padding-bottom: 180px !important; }
    .upload-btn {
        background: #f3f4f6;
        border: 1px dashed #d1d5db;
        border-radius: 12px;
        padding: 10px;
        text-align: center;
        font-size: 13px;
        color: #6b7280;
        cursor: pointer;
    }
    .upload-btn:hover { border-color: #6366f1; color: #6366f1; }
    .header-text {
        text-align: center;
        padding: 40px 0 20px;
    }
    .header-text h1 {
        font-size: 28px;
        font-weight: 700;
        background: linear-gradient(135deg, #667eea, #764ba2);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0;
    }
    .header-text p {
        color: #6b7280;
        font-size: 14px;
        margin: 6px 0 0;
    }
    .welcome-box {
        text-align: center;
        padding: 60px 20px;
        color: #6b7280;
    }
    .welcome-box h2 { font-size: 22px; font-weight: 600; color: #374151; margin-bottom: 8px; }
    .welcome-box p { font-size: 14px; margin: 4px 0; }
    .subtext { font-size: 12px; color: #9ca3af; }
    .divider { border: none; border-top: 1px solid #f3f4f6; margin: 16px 0; }
    .stSpinner > div { border-color: #667eea !important; }
    [data-testid="stDecoration"] { display: none; }
    #stDecoration { display: none; }
    footer { display: none; }
</style>
""", unsafe_allow_html=True)

if "ocr" not in st.session_state:
    st.session_state.ocr = HandwritingOCR()
if "solver" not in st.session_state:
    st.session_state.solver = ProblemSolver()
if "messages" not in st.session_state:
    st.session_state.messages = []
if "pending_solve" not in st.session_state:
    st.session_state.pending_solve = None

st.markdown('<div class="header-text"><h1>AI Problem Solver</h1><p>Math · Physics · Chemistry — step by step</p></div>', unsafe_allow_html=True)

st.markdown('<div class="chat-container">', unsafe_allow_html=True)

for msg in st.session_state.messages:
    if msg["role"] == "user":
        st.markdown(f'<div class="msg-user">{msg["content"]}</div>', unsafe_allow_html=True)
    else:
        content = msg["content"]
        st.markdown(f'<div class="msg-assistant">{content}</div>', unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)

if st.session_state.pending_solve:
    problem_text = st.session_state.pending_solve
    st.session_state.pending_solve = None

    st.session_state.messages.append({"role": "user", "content": problem_text})

    with st.spinner("🔍 Searching web for formulas... ⚙️ Solving..."):
        result = st.session_state.solver.solve(problem_text)

    solution = result.get("solution", {})
    problem_type = result.get("type", "unknown")

    badge_map = {"math": "📐 Mathematics", "physics": "⚡ Physics", "chemistry": "🧪 Chemistry", "unknown": "❓ Unknown"}
    badge_cls = problem_type if problem_type in badge_map else "unknown"
    badge_label = badge_map[badge_cls]

    parts = [f'<span class="badge badge-{badge_cls}">{badge_label}</span>']

    steps = solution.get("steps", [])
    if steps:
        for i, step in enumerate(steps, 1):
            detail = step.get("detail", "")
            parts.append(f'<div class="solution-step"><strong>Step {i}: {step.get("step", "")}</strong><br>{detail}</div>')

    if solution.get("solved"):
        answer = solution.get("answer", "")
        if answer:
            parts.append(f'<div class="answer-box">✅ {answer}</div>')
    else:
        error = solution.get("error", "Could not solve this problem.")
        parts.append(f'<div style="color:#dc2626;padding:12px 0;">❌ {error}</div>')

    formula = solution.get("formula") or solution.get("formula_name")
    if formula:
        parts.append(f'<div class="subtext" style="margin-top:6px;">Formula: {formula}</div>')

    web_search = result.get("web_search", {})
    refs = web_search.get("results", []) if web_search else []
    if refs:
        parts.append('<div style="margin-top:14px;padding-top:12px;border-top:1px solid #e5e7eb;">')
        parts.append('<div class="subtext" style="font-weight:600;margin-bottom:6px;">🔍 Web References</div>')
        for r in refs[:2]:
            title = r.get("title", "")
            href = r.get("href", "")
            snippet = r.get("body", "")[:120]
            if href:
                parts.append(f'<div style="font-size:13px;margin:4px 0;"><a href="{href}" target="_blank" style="color:#6366f1;text-decoration:none;">{title}</a><br><span style="color:#6b7280;font-size:12px;">{snippet}</span></div>')
        parts.append('</div>')

    explanation = result.get("explanation", "")
    if explanation and "**Solution Steps:**" in explanation:
        sections = explanation.split("**Solution Steps:**")
        if len(sections) > 1:
            after_steps = sections[1]
            lines = after_steps.split("\n")
            explanation_text = "\n".join(lines)
        else:
            explanation_text = explanation
    elif explanation:
        explanation_text = explanation
    else:
        explanation_text = ""

    html = "".join(parts)
    st.session_state.messages.append({"role": "assistant", "content": html})
    st.rerun()

st.markdown("""
<div class="input-area">
<div style="max-width:768px;margin:0 auto;">
""", unsafe_allow_html=True)

col_input, col_upload = st.columns([6, 1])

with col_input:
    user_input = st.chat_input("Type your problem here... (e.g., 'Solve x² + 5x + 6 = 0')")

with col_upload:
    with st.popover("📷", help="Upload image"):
        img_source = st.radio("", ["Upload", "Camera"], horizontal=True, label_visibility="collapsed")
        image = None
        if img_source == "Upload":
            uploaded = st.file_uploader("Choose image", type=["jpg", "jpeg", "png", "bmp", "tiff"], label_visibility="collapsed")
            if uploaded:
                image = cv2.imdecode(np.frombuffer(uploaded.read(), np.uint8), cv2.IMREAD_COLOR)
        else:
            camera = st.camera_input("Take photo", label_visibility="collapsed")
            if camera:
                image = cv2.imdecode(np.frombuffer(camera.getvalue(), np.uint8), cv2.IMREAD_COLOR)
        if image is not None:
            with st.spinner("Reading text..."):
                text = st.session_state.ocr.extract_text(image, method="easyocr")
            if text.strip():
                st.session_state.pending_solve = text.strip()
                st.rerun()
            else:
                st.warning("No text detected.")

if user_input:
    st.session_state.pending_solve = user_input
    st.rerun()

st.markdown("</div></div>", unsafe_allow_html=True)

if not st.session_state.messages:
    st.markdown("""
    <div class="welcome-box">
        <h2>What would you like to solve?</h2>
        <p>Type a problem below, or upload an image of handwritten work.</p>
        <p class="subtext">Examples: "x² + 5x + 6 = 0" · "Force on 5kg at 2m/s²" · "Balance H₂ + O₂ → H₂O"</p>
    </div>
    """, unsafe_allow_html=True)
