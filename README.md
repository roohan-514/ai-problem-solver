# AI Problem Solver 🤖

An intelligent application that scans handwritten problems from camera or images, automatically classifies them as **Mathematics**, **Physics**, or **Chemistry**, and solves them step-by-step with explanations.

## Features

- **📷 Handwriting OCR** — Read handwritten problems via camera or image upload (EasyOCR + TrOCR)
- **🤖 Smart Classification** — Auto-detects whether the problem is Math, Physics, or Chemistry
- **🔢 Step-by-Step Solving** — Detailed working for every problem
- **📋 Multi-Input Support** — Scan, type, or paste problems
- **⚡ Physics Solver** — Force, kinematics, energy, Ohm's law, waves, pressure, density
- **🧪 Chemistry Solver** — Equation balancing, mole calculations, pH/pOH, stoichiometry
- **📐 Math Solver** — Equations, derivatives, integrals, limits, simplification, systems

## Quick Start

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Usage

1. **Scan** — Take a photo or upload an image of a handwritten problem
2. **Type** — Type your problem directly
3. **Paste** — Paste text from clipboard

The app automatically classifies and solves the problem with step-by-step explanations.

## Tech Stack

- **Streamlit** — UI framework
- **EasyOCR / TrOCR** — Handwriting recognition
- **SymPy** — Symbolic mathematics
- **OpenCV** — Image preprocessing
- **Transformers** — Transformer-based OCR model

## Examples

| Input | Output |
|-------|--------|
| `F = ma, m = 10 kg, a = 2 m/s²` | Force = 20 N |
| `x² + 5x + 6 = 0` | x = -2, -3 |
| `Balance H₂ + O₂ → H₂O` | 2H₂ + O₂ → 2H₂O |
| `pH of 0.001 M HCl` | pH = 3.0 |
