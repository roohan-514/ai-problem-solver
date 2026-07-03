import re
import math
import sympy as sp


FORMULAS = {
    "newton_second": {
        "name": "Newton's Second Law",
        "formula": "F = ma",
        "symbols": {"F": "Force (N)", "m": "Mass (kg)", "a": "Acceleration (m/s²)"},
        "solve": lambda **k: k.get("m", 1) * k.get("a", 0) if "F" not in k else (
            k["F"] / k["a"] if "m" not in k else k["F"] / k["m"]
        ),
    },
    "kinematics_1": {
        "name": "Kinematics (v = u + at)",
        "formula": "v = u + at",
        "symbols": {"v": "Final velocity (m/s)", "u": "Initial velocity (m/s)", "a": "Acceleration (m/s²)", "t": "Time (s)"},
        "solve": lambda **k: None,
    },
    "kinematics_2": {
        "name": "Kinematics (s = ut + ½at²)",
        "formula": "s = ut + ½at²",
        "symbols": {"s": "Displacement (m)", "u": "Initial velocity (m/s)", "t": "Time (s)", "a": "Acceleration (m/s²)"},
        "solve": lambda **k: None,
    },
    "kinematics_3": {
        "name": "Kinematics (v² = u² + 2as)",
        "formula": "v² = u² + 2as",
        "symbols": {"v": "Final velocity (m/s)", "u": "Initial velocity (m/s)", "a": "Acceleration (m/s²)", "s": "Displacement (m)"},
        "solve": lambda **k: None,
    },
    "kinetic_energy": {
        "name": "Kinetic Energy",
        "formula": "KE = ½mv²",
        "symbols": {"KE": "Kinetic Energy (J)", "m": "Mass (kg)", "v": "Velocity (m/s)"},
        "solve": lambda **k: 0.5 * k.get("m", 1) * k.get("v", 0) ** 2 if "KE" not in k else (
            math.sqrt(2 * k["KE"] / k["m"]) if "v" not in k else 2 * k["KE"] / k["v"] ** 2
        ),
    },
    "potential_energy": {
        "name": "Gravitational Potential Energy",
        "formula": "PE = mgh",
        "symbols": {"PE": "Potential Energy (J)", "m": "Mass (kg)", "g": "Gravity (m/s²)", "h": "Height (m)"},
        "solve": lambda **k: k.get("m", 1) * k.get("g", 9.8) * k.get("h", 1) if "PE" not in k else (
            k["PE"] / (k["g"] * k["h"]) if "m" not in k else k["PE"] / (k["m"] * k["h"])
        ),
    },
    "ohms_law": {
        "name": "Ohm's Law",
        "formula": "V = IR",
        "symbols": {"V": "Voltage (V)", "I": "Current (A)", "R": "Resistance (Ω)"},
        "solve": lambda **k: k.get("I", 1) * k.get("R", 1) if "V" not in k else (
            k["V"] / k["R"] if "I" not in k else k["V"] / k["I"]
        ),
    },
    "power": {
        "name": "Power",
        "formula": "P = W/t",
        "symbols": {"P": "Power (W)", "W": "Work (J)", "t": "Time (s)"},
        "solve": lambda **k: k.get("W", 1) / k.get("t", 1) if "P" not in k else None,
    },
    "wave_speed": {
        "name": "Wave Speed",
        "formula": "v = fλ",
        "symbols": {"v": "Wave speed (m/s)", "f": "Frequency (Hz)", "λ": "Wavelength (m)"},
        "solve": lambda **k: k.get("f", 1) * k.get("λ", 1) if "v" not in k else None,
    },
    "pressure": {
        "name": "Pressure",
        "formula": "P = F/A",
        "symbols": {"P": "Pressure (Pa)", "F": "Force (N)", "A": "Area (m²)"},
        "solve": lambda **k: k.get("F", 1) / k.get("A", 1) if "P" not in k else None,
    },
    "density": {
        "name": "Density",
        "formula": "ρ = m/V",
        "symbols": {"ρ": "Density (kg/m³)", "m": "Mass (kg)", "V": "Volume (m³)"},
        "solve": lambda **k: k.get("m", 1) / k.get("V", 1) if "ρ" not in k else None,
    },
}

PATTERN_UNITS = {
    r'(\d+\.?\d*)\s*(m/s²|ms-2)\b': ('a', float),
    r'(\d+\.?\d*)\s*(m/s|ms-1)\b': ('v', float),
    r'(\d+\.?\d*)\s*(N|newton)\b(?!\w)': ('F', float),
    r'(\d+\.?\d*)\s*(kg)\b': ('m', float),
    r'(\d+\.?\d*)\s*(g)\b(?![\w/])': ('m_small', float),
    r'(\d+\.?\d*)\s*(m)\b(?![\w/])': ('s', float),
    r'(\d+\.?\d*)\s*(s)\b(?![\w/])': ('t', float),
    r'(\d+\.?\d*)\s*(J|joule)\b': ('E', float),
    r'(\d+\.?\d*)\s*(W|watt)\b': ('P', float),
    r'(\d+\.?\d*)\s*(V|volt)\b': ('V', float),
    r'(\d+\.?\d*)\s*(A|amp)\b': ('I', float),
    r'(\d+\.?\d*)\s*(Ω|ohm)\b': ('R', float),
    r'(\d+\.?\d*)\s*(Hz)\b': ('f', float),
    r'(\d+\.?\d*)\s*(Pa|pascal)\b': ('P', float),
    r'(\d+\.?\d*)\s*(°C|K)\b(?!g)': ('T', float),
}


class PhysicsSolver:
    def __init__(self):
        self.formulas = FORMULAS

    def solve(self, text: str) -> dict:
        steps = []
        extracted = self._extract_values(text)

        steps.append({"step": "Extract known values", "detail": f"Parameters detected: {extracted}"})

        if not extracted:
            return {"solved": False, "error": "Could not extract physical quantities from the text."}

        identified = self._identify_formula(text, extracted)
        if not identified:
            return {"solved": False, "error": "Could not identify a known physics formula.", "extracted": extracted}

        formula_key = identified["key"]
        formula_info = self.formulas[formula_key]

        steps.append({"step": "Identify formula", "detail": f"Using {formula_info['name']}: {formula_info['formula']}"})

        result = self._compute(formula_key, extracted, steps)

        return {
            "solved": result.get("solved", False),
            "formula": formula_info["formula"],
            "formula_name": formula_info["name"],
            "steps": steps,
            "result": result.get("result"),
            "answer": result.get("answer"),
            "units": result.get("units"),
            "error": result.get("error"),
        }

    def _extract_values(self, text: str) -> dict:
        extracted = {}
        numbers = re.findall(r'(\d+\.?\d*)', text)

        for pattern, (key, converter) in PATTERN_UNITS.items():
            matches = re.findall(pattern, text, re.IGNORECASE)
            for m in matches:
                val = converter(m[0]) if isinstance(m, tuple) else converter(m)
                if m[0] == m and isinstance(m, tuple) and len(m) > 1:
                    val = converter(m[0])

                if key == 'm_small':
                    extracted['m'] = val / 1000.0
                elif key not in extracted:
                    extracted[key] = val

        keywords = {
            r'(?:force|Force|FORCE)\s*[=:≈]?\s*(\d+\.?\d*)': 'F',
            r'(?:mass|Mass|MASS)\s*[=:≈]?\s*(\d+\.?\d*)': 'm',
            r'(?:acceleration|Acceleration|ACCELERATION)\s*[=:≈]?\s*(\d+\.?\d*)': 'a',
            r'(?:velocity|speed|Velocity|Speed|VELOCITY|SPEED)\s*[=:≈]?\s*(\d+\.?\d*)': 'v',
            r'(?:initial\s*speed|initial\s*velocity|u)\s*[=:≈]?\s*(\d+\.?\d*)': 'u',
            r'(?:final\s*speed|final\s*velocity|v)\s*[=:≈]?\s*(\d+\.?\d*)': 'v',
            r'(?:time|Time|TIME)\s*[=:≈]?\s*(\d+\.?\d*)': 't',
            r'(?:distance|displacement|height|Distance|Displacement|Height)\s*[=:≈]?\s*(\d+\.?\d*)': 's',
            r'(?:energy|work|Energy|Work|ENERGY|WORK)\s*[=:≈]?\s*(\d+\.?\d*)': 'E',
            r'(?:power|Power|POWER)\s*[=:≈]?\s*(\d+\.?\d*)': 'P',
            r'(?:voltage|potential\.diff)\s*[=:≈]?\s*(\d+\.?\d*)': 'V',
            r'(?:current|Current|CURRENT)\s*[=:≈]?\s*(\d+\.?\d*)': 'I',
            r'(?:resistance|Resistance|RESISTANCE)\s*[=:≈]?\s*(\d+\.?\d*)': 'R',
            r'(?:frequency|Frequency|FREQUENCY)\s*[=:≈]?\s*(\d+\.?\d*)': 'f',
            r'(?:wavelength|λ|lambda)\s*[=:≈]?\s*(\d+\.?\d*)': 'lam',
            r'(?:gravity|g)\s*[=:≈]?\s*(9\.?8*|10)\b': 'g',
        }

        for pattern, key in keywords.items():
            matches = re.findall(pattern, text, re.IGNORECASE)
            for m in matches:
                try:
                    val = float(m)
                    if key not in extracted:
                        extracted[key] = val
                except ValueError:
                    pass

        if 'g' not in extracted:
            extracted['g'] = 9.8

        return extracted

    def _identify_formula(self, text: str, extracted: dict) -> dict:
        keys = set(extracted.keys())
        candidates = []

        text_lower = text.lower()

        if 'F' in keys and 'm' in keys and 'a' in keys:
            candidates.append(("newton_second", 10))
        if ('v' in keys and 'u' in keys and 't' in keys and 'a' in keys):
            candidates.append(("kinematics_1", 9))
        if ('s' in keys and 'u' in keys and 't' in keys and 'a' in keys):
            candidates.append(("kinematics_2", 9))
        if ('v' in keys and 'u' in keys and 'a' in keys and 's' in keys):
            candidates.append(("kinematics_3", 9))
        if ('E' in keys or 'KE' in keys) and 'm' in keys and 'v' in keys:
            candidates.append(("kinetic_energy", 8))
        if ('E' in keys or 'PE' in keys) and 'm' in keys and 'h' in keys:
            candidates.append(("potential_energy", 8))
        if 'V' in keys and 'I' in keys and 'R' in keys:
            candidates.append(("ohms_law", 8))
        if ('P' in keys and 'E' in keys and 't' in keys) or re.search(r'\b(power|work\s*.*\s*time)\b', text_lower):
            candidates.append(("power", 7))
        if ('f' in keys and 'lam' in keys) or re.search(r'\b(wave|frequency|wavelength)\b', text_lower):
            candidates.append(("wave_speed", 7))

        if 'F' in keys and 'A' in keys and re.search(r'\b(pressure|pascal)\b', text_lower):
            candidates.append(("pressure", 6))
        if 'm' in keys and 'V' in keys and re.search(r'\b(density|ρ|rho)\b', text_lower):
            candidates.append(("density", 6))

        if re.search(r'\b(kinetic|½mv²)\b', text_lower) and 'm' in keys:
            candidates.append(("kinetic_energy", 5))
        if re.search(r'\b(potential|mgh)\b', text_lower) and 'm' in keys:
            candidates.append(("potential_energy", 5))
        if re.search(r'\b(ohm|voltage|current|resistance)\b', text_lower):
            candidates.append(("ohms_law", 4))
        if re.search(r'\b(newton|force|mass.*accel)\b', text_lower):
            candidates.append(("newton_second", 4))

        if candidates:
            candidates.sort(key=lambda x: -x[1])
            return {"key": candidates[0][0], "confidence": candidates[0][1]}
        return None

    def _compute(self, formula_key: str, extracted: dict, steps: list) -> dict:
        try:
            if formula_key == "newton_second":
                F = extracted.get('F')
                m = extracted.get('m')
                a = extracted.get('a')
                if F and m and a:
                    steps.append({"step": "Verify", "detail": f"F = {F} N, m = {m} kg, a = {a} m/s²"})
                    calculated = m * a
                    if abs(calculated - F) < 0.01:
                        steps.append({"step": "Check", "detail": f"Confirmed: F = {m} × {a} = {calculated} N"})
                        return {"solved": True, "result": calculated, "answer": f"F = {calculated} N", "units": "N"}
                if F and m and not a:
                    a = F / m
                    steps.append({"step": "Solve for a", "detail": f"a = F/m = {F}/{m} = {a} m/s²"})
                    return {"solved": True, "result": a, "answer": f"a = {a} m/s²", "units": "m/s²"}
                if F and a and not m:
                    m = F / a
                    steps.append({"step": "Solve for m", "detail": f"m = F/a = {F}/{a} = {m} kg"})
                    return {"solved": True, "result": m, "answer": f"m = {m} kg", "units": "kg"}
                if m and a and not F:
                    F = m * a
                    steps.append({"step": "Apply F = ma", "detail": f"F = {m} × {a} = {F} N"})
                    return {"solved": True, "result": F, "answer": f"F = {F} N", "units": "N"}

            elif formula_key == "kinematics_1":
                u = extracted.get('u', 0)
                a_val = extracted.get('a')
                t_val = extracted.get('t')
                v_val = extracted.get('v')
                if u is not None and a_val is not None and t_val is not None and v_val is None:
                    v = u + a_val * t_val
                    steps.append({"step": "Apply v = u + at", "detail": f"v = {u} + ({a_val})({t_val}) = {v} m/s"})
                    return {"solved": True, "result": v, "answer": f"v = {v} m/s", "units": "m/s"}
                if v_val is not None and u is not None and a_val is not None and t_val is None:
                    t = (v_val - u) / a_val
                    steps.append({"step": "Solve for t", "detail": f"t = (v-u)/a = ({v_val}-{u})/{a_val} = {t} s"})
                    return {"solved": True, "result": t, "answer": f"t = {t} s", "units": "s"}

            elif formula_key == "kinetic_energy":
                m = extracted.get('m')
                v = extracted.get('v')
                KE = extracted.get('E')
                if m and v and not KE:
                    KE = 0.5 * m * v ** 2
                    steps.append({"step": "Apply KE = ½mv²", "detail": f"KE = ½ × {m} × ({v})² = {KE} J"})
                    return {"solved": True, "result": KE, "answer": f"KE = {KE} J", "units": "J"}
                if KE and m and not v:
                    v = math.sqrt(2 * KE / m)
                    steps.append({"step": "Solve for v", "detail": f"v = √(2KE/m) = √(2×{KE}/{m}) = {v} m/s"})
                    return {"solved": True, "result": v, "answer": f"v = {v} m/s", "units": "m/s"}

            elif formula_key == "potential_energy":
                m = extracted.get('m')
                h = extracted.get('h') or extracted.get('s')
                g = extracted.get('g', 9.8)
                PE = extracted.get('E')
                if m and h and not PE:
                    PE = m * g * h
                    steps.append({"step": "Apply PE = mgh", "detail": f"PE = {m} × {g} × {h} = {PE} J"})
                    return {"solved": True, "result": PE, "answer": f"PE = {PE} J", "units": "J"}

            elif formula_key == "ohms_law":
                V = extracted.get('V')
                I = extracted.get('I')
                R = extracted.get('R')
                if I and R and not V:
                    V = I * R
                    steps.append({"step": "Apply V = IR", "detail": f"V = {I} × {R} = {V} V"})
                    return {"solved": True, "result": V, "answer": f"V = {V} V", "units": "V"}
                if V and I and not R:
                    R = V / I
                    steps.append({"step": "Solve for R", "detail": f"R = V/I = {V}/{I} = {R} Ω"})
                    return {"solved": True, "result": R, "answer": f"R = {R} Ω", "units": "Ω"}
                if V and R and not I:
                    I = V / R
                    steps.append({"step": "Solve for I", "detail": f"I = V/R = {V}/{R} = {I} A"})
                    return {"solved": True, "result": I, "answer": f"I = {I} A", "units": "A"}

            elif formula_key == "wave_speed":
                f = extracted.get('f')
                lam = extracted.get('lam')
                v = extracted.get('v')
                if f and lam and not v:
                    v = f * lam
                    steps.append({"step": "Apply v = fλ", "detail": f"v = {f} × {lam} = {v} m/s"})
                    return {"solved": True, "result": v, "answer": f"v = {v} m/s", "units": "m/s"}

            return {"solved": False, "error": "Insufficient values for the identified formula."}

        except Exception as e:
            return {"solved": False, "error": str(e)}
