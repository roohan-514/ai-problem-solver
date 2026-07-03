import re


PHYSICS_KEYWORDS = [
    r'\b(force|mass|acceleration|velocity|speed|distance|displacement|time|energy|power|work|momentum|impulse|torque|angular|friction|gravity|g\s*=\s*9\.?8|newton|joule|watt|pascal|voltage|current|resistance|ohm|capacitance|inductance|frequency|wavelength|amplitude|wave|refraction|reflection|lens|mirror|focal|charge|electric|magnetic|field|potential|kinetic|potential\s*energy|projectile|circuit|resistor|capacitor|inductor|spring|oscillation|pendulum|thermodynamics|heat|temperature|pressure|volume|boyle|charles|ideal\s*gas|bernoulli|density|buoyancy|archimedes)\b',
    r'\b(F|m|a|v|u|s|t|g|h|ω|τ|λ|f|T|E|P|W|I|V|R|C|L|Q|B|Φ|ε|μ|ρ)\s*=',
    r'(?:\d+\.?\d*)\s*(?:m/s|m/s²|N|J|W|Pa|Hz|Ω|C|V|A|T|eV|kg|m|cm|mm|km|g)\b',
]

CHEMISTRY_KEYWORDS = [
    r'\b(reaction|equation|balance|mole|molar|mass|atomic|molecular|formula|compound|element|isotope|oxidation|reduction|redox|acid|base|salt|precipitate|gas|aqueous|solid|liquid|catalyst|enthalpy|entropy|gibbs|equilibrium|rate|concentration|pH|pOH|titration|buffer|solution|solubility|electrolysis|faraday|nernst|half.?life|radioactive|decay|orbital|electron|proton|neutron|valence|stoichiometry|limiting|reactant|product|yield|theoretical|percentage)\b',
    r'\b[Hh][2]\s*[Oo]|[Nn][Aa][Cc][Ll]|[Cc][Oo][2]|[Nn][Hh][3]|[Cc][Hh][4]|[Hh][2][Ss][Oo][4]|[Nn][Aa][Oo][Hh]|[Hh][Cc][Ll]\b',
    r'\b(mol|M|g/mol|L|mL|atm|torr|kJ|kcal|°C|K|g|cm³)\b',
]

CHEMISTRY_KEYWORDS_CASE_SENSITIVE = [
    r'\b(?:[A-Z][a-z]?\d*){2,}\b',
]

MATH_KEYWORDS = [
    r'\b(solve|find|evaluate|simplify|integrate|differentiate|derivative|integral|limit|sum|series|equation|inequality|polynomial|quadratic|linear|matrix|determinant|inverse|transpose|vector|scalar|calculus|algebra|trigonometry|geometry|theorem|proof|graph|plot|function|domain|range|root|factor|expand|logarithm|exponential)\b',
    r'[=<>]=?|±|∫|∑|∏|√|∞|π|θ|Δ|∂',
    r'\by\s*=\s*|f\(x\)|g\(x\)|dy/dx|d/dx',
    r'\b(sin|cos|tan|cot|sec|csc|log|ln|exp|sqrt|lim)\s*\(',
]

PHYSICS_SOLVABLE = [
    r'(?:force|mass|acceleration|F\s*=|\bF\b.*=|\ba\b.*=)',
    r'(?:velocity|speed|distance|time|v\s*=.*\b[uv]\b|\bs\s*=)',
    r'(?:energy|kinetic|potential|work|power|E\s*=|\bKE\b|\bPE\b)',
    r'(?:circuit|resistance|current|voltage|V\s*=|\bI\b.*=|\bR\b.*=)',
    r'(?:wave|frequency|wavelength|λ|f\s*=)',
    r'(?:pressure|volume|temperature|P\s*=|\bV\b.*=)',
]

CHEMISTRY_SOLVABLE = [
    r'(?:balance|equation.*reaction)',
    r'\b\d+\s*[A-Z][a-z]?\d*\s*\+\s*',
    r'->|⇌|⟶',
    r'(?:mole|molar|mol|M\s*=)',
    r'(?:pH|pOH|\[H\+\]|\[OH-\])',
    r'(?:limiting|yield|theoretical|percent)',
]


class ProblemClassifier:
    def classify(self, text: str) -> dict:
        text_lower = text.lower()
        math_score = self._score(text_lower, MATH_KEYWORDS, True)
        physics_score = self._score(text_lower, PHYSICS_KEYWORDS, True)
        chemistry_score = self._score(text_lower, CHEMISTRY_KEYWORDS, True)
        chemistry_score += self._score(text, CHEMISTRY_KEYWORDS_CASE_SENSITIVE, False)

        physics_solvable_score = self._score(text_lower, PHYSICS_SOLVABLE, True)
        chemistry_solvable_score = self._score(text_lower, CHEMISTRY_SOLVABLE, True)

        scores = {
            "math": math_score,
            "physics": physics_score + physics_solvable_score * 0.5,
            "chemistry": chemistry_score + chemistry_solvable_score * 0.5,
        }

        total = sum(scores.values())
        if total == 0:
            return {"type": "unknown", "confidence": 0.0, "scores": scores}

        best_type = max(scores, key=scores.get)
        confidence = scores[best_type] / total

        return {
            "type": best_type,
            "confidence": round(confidence, 3),
            "scores": scores,
        }

    def _score(self, text: str, patterns: list, ignore_case: bool = True) -> float:
        score = 0.0
        flags = re.IGNORECASE if ignore_case else 0
        for pattern in patterns:
            matches = re.findall(pattern, text, flags)
            score += len(matches)
        return score


def classify_problem(text: str) -> dict:
    classifier = ProblemClassifier()
    return classifier.classify(text)
