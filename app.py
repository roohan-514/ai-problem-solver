import os
import sys
import io
import cv2
import numpy as np
from PIL import Image

import streamlit as st

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from modules.ocr import HandwritingOCR
from modules.solver import ProblemSolver


st.set_page_config(
    page_title="AI Problem Solver",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        margin-bottom: 0.5rem;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .sub-header {
        font-size: 1rem;
        color: #666;
        margin-bottom: 2rem;
    }
    .result-box {
        background: #f8f9fa;
        border-radius: 10px;
        padding: 1.5rem;
        border: 1px solid #e0e0e0;
        margin: 1rem 0;
    }
    .step-box {
        background: white;
        border-left: 4px solid #667eea;
        padding: 0.8rem 1rem;
        margin: 0.5rem 0;
        border-radius: 0 8px 8px 0;
        box-shadow: 0 1px 3px rgba(0,0,0,0.08);
    }
    .badge-math {
        background: #e3f2fd;
        color: #1565c0;
        padding: 4px 12px;
        border-radius: 12px;
        font-weight: 600;
        font-size: 0.85rem;
    }
    .badge-physics {
        background: #e8f5e9;
        color: #2e7d32;
        padding: 4px 12px;
        border-radius: 12px;
        font-weight: 600;
        font-size: 0.85rem;
    }
    .badge-chemistry {
        background: #fce4ec;
        color: #c62828;
        padding: 4px 12px;
        border-radius: 12px;
        font-weight: 600;
        font-size: 0.85rem;
    }
    .badge-unknown {
        background: #f5f5f5;
        color: #616161;
        padding: 4px 12px;
        border-radius: 12px;
        font-weight: 600;
        font-size: 0.85rem;
    }
</style>
""", unsafe_allow_html=True)

st.markdown('<p class="main-header">🧠 AI Problem Solver</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Scan handwritten problems or type them in. I\'ll solve math, physics, and chemistry problems step by step.</p>', unsafe_allow_html=True)

if "ocr" not in st.session_state:
    st.session_state.ocr = HandwritingOCR()
if "solver" not in st.session_state:
    st.session_state.solver = ProblemSolver()

tab1, tab2, tab3 = st.tabs(["📷 Scan Image", "⌨️ Type Problem", "📋 Paste Text"])

with tab1:
    col1, col2 = st.columns([3, 2])

    with col1:
        st.markdown("### Upload or capture an image")
        img_source = st.radio("Image source:", ["Upload from device", "Camera capture"], horizontal=True)

        image = None
        if img_source == "Upload from device":
            uploaded = st.file_uploader("Choose an image", type=["jpg", "jpeg", "png", "bmp", "tiff"])
            if uploaded:
                bytes_data = uploaded.read()
                image = cv2.imdecode(np.frombuffer(bytes_data, np.uint8), cv2.IMREAD_COLOR)
        else:
            camera = st.camera_input("Take a picture")
            if camera:
                bytes_data = camera.getvalue()
                image = cv2.imdecode(np.frombuffer(bytes_data, np.uint8), cv2.IMREAD_COLOR)

        if image is not None:
            st.image(cv2.cvtColor(image, cv2.COLOR_BGR2RGB), caption="Input image", use_container_width=True)

            ocr_method = st.selectbox("OCR Engine:", ["easyocr", "trocr"], index=0,
                                        help="EasyOCR is faster. TrOCR is more accurate for handwriting.")

            with st.spinner("Reading handwritten text..."):
                try:
                    recognized_text = st.session_state.ocr.extract_text(image, method=ocr_method)
                    st.session_state.recognized_text = recognized_text
                    st.success("Text extracted!")
                    st.text_area("Recognized text:", recognized_text, height=100)
                except Exception as e:
                    st.error(f"OCR failed: {e}")

    with col2:
        st.markdown("### Tips for best results")
        tips = [
            "✍️ Use clear, dark handwriting on white paper",
            "📐 Keep the page flat and well-lit",
            "📏 Frame the problem in the center",
            "🔤 Write math symbols clearly",
            "🧪 For chemistry, write formulas like H2SO4",
        ]
        for tip in tips:
            st.markdown(f"- {tip}")

        if st.button("🧠 Solve from Image", use_container_width=True, type="primary"):
            if "recognized_text" in st.session_state and st.session_state.recognized_text.strip():
                st.session_state.problem_input = st.session_state.recognized_text
                st.session_state.solve_requested = True
                st.rerun()
            else:
                st.warning("No text recognized yet. Upload or capture an image first.")

with tab2:
    st.markdown("### Type your problem")
    example = st.selectbox(
        "Try an example:",
        ["", "Solve x² + 5x + 6 = 0", "Differentiate x³ + 2x² - 5x + 1",
         "A force of 20 N acts on a 5 kg mass. Find acceleration.",
         "Balance H2 + O2 → H2O", "Find the pH of 0.001 M HCl",
         "Calculate kinetic energy of a 2 kg object moving at 3 m/s",
         "Evaluate ∫ 2x dx", "Simplify (x+2)(x-3)"]
    )

    manual_input = st.text_area(
        "Or type your own problem:",
        value=example if example else "",
        height=120,
        placeholder="e.g., Solve 2x + 5 = 13 or What is the force on a 10 kg mass accelerating at 2 m/s²?",
    )

    if st.button("🧠 Solve", use_container_width=True, type="primary"):
        if manual_input.strip():
            st.session_state.problem_input = manual_input.strip()
            st.session_state.solve_requested = True
            st.rerun()

with tab3:
    st.markdown("### Paste text from clipboard")
    pasted = st.text_area(
        "Paste your problem here:",
        height=150,
        placeholder="Paste any physics, chemistry, or math problem...",
    )
    if st.button("🧠 Solve from Paste", use_container_width=True, type="primary"):
        if pasted.strip():
            st.session_state.problem_input = pasted.strip()
            st.session_state.solve_requested = True
            st.rerun()

st.markdown("---")

if st.session_state.get("solve_requested") and st.session_state.get("problem_input"):
    problem_text = st.session_state.problem_input

    with st.spinner("🔍 Analyzing and solving..."):
        result = st.session_state.solver.solve(problem_text)

    col_result, col_explanation = st.columns([2, 3])

    with col_result:
        st.markdown("### 📊 Analysis")

        problem_type = result.get("type", "unknown")
        badge_class = f"badge-{problem_type}" if problem_type in ["math", "physics", "chemistry"] else "badge-unknown"
        badge_label = {"math": "📐 Mathematics", "physics": "⚡ Physics", "chemistry": "🧪 Chemistry"}.get(problem_type, "❓ Unknown")

        st.markdown(f'<span class="{badge_class}">{badge_label}</span>', unsafe_allow_html=True)

        st.markdown("#### Problem")
        st.markdown(f"> {problem_text}")

        solution = result.get("solution", {})
        solved = solution.get("solved", False)

        if solved:
            st.markdown("#### ✅ Solved!")

            answer = solution.get("answer", "")
            if answer:
                st.markdown(f"**Answer:** {answer}")

            formula = solution.get("formula") or solution.get("formula_name")
            if formula:
                st.markdown(f"**Formula:** {formula}")

            if "result" in solution and solution["result"] is not None:
                st.markdown(f"**Value:** {solution['result']}")
        else:
            st.markdown("#### ❌ Could not solve")
            error = solution.get("error", "Unknown error")
            st.warning(error)

        if result.get("classification"):
            cls = result["classification"]
            scores = cls.get("scores", {})
            st.markdown("#### Confidence Scores")
            for prob_type, score in sorted(scores.items(), key=lambda x: -x[1]):
                bar_width = min(score * 20, 100)
                st.markdown(f"""
                <div style="margin: 4px 0;">
                    <span style="width: 80px; display: inline-block;">{prob_type}:</span>
                    <span style="display: inline-block; width: {bar_width}px; height: 10px;
                          background: linear-gradient(90deg, #667eea, #764ba2);
                          border-radius: 5px; margin-right: 8px;"></span>
                    <span>{score:.1f}</span>
                </div>
                """, unsafe_allow_html=True)

    with col_explanation:
        st.markdown("### 📝 Step-by-Step Solution")

        steps = solution.get("steps", [])
        if steps:
            for i, step in enumerate(steps, 1):
                st.markdown(f"""
                <div class="step-box">
                    <strong>Step {i}: {step.get('step', '')}</strong><br>
                    {step.get('detail', '')}
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No detailed steps generated for this problem.")

        st.markdown("### 💡 Explanation")
        explanation = result.get("explanation", "")
        st.markdown(explanation)

        st.markdown("---")
        st.caption("Powered by SymPy, EasyOCR, and Streamlit")

    del st.session_state.solve_requested
    del st.session_state.problem_input

st.markdown("---")
st.markdown("### 🚀 Features")
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.markdown("**📷 Handwriting OCR**\nRead handwritten problems from camera or images")
with col2:
    st.markdown("**🤖 Smart Classification**\nAuto-detects Math, Physics, or Chemistry")
with col3:
    st.markdown("**🔢 Step-by-Step Solving**\nDetailed working for every problem")
with col4:
    st.markdown("**📋 Copy-Paste Support**\nType or paste problems directly")
