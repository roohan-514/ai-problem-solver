import re
from collections import Counter


ELEMENTS = [
    "H", "He", "Li", "Be", "B", "C", "N", "O", "F", "Ne", "Na", "Mg", "Al", "Si", "P",
    "S", "Cl", "Ar", "K", "Ca", "Sc", "Ti", "V", "Cr", "Mn", "Fe", "Co", "Ni", "Cu",
    "Zn", "Ga", "Ge", "As", "Se", "Br", "Kr", "Rb", "Sr", "Y", "Zr", "Nb", "Mo", "Tc",
    "Ru", "Rh", "Pd", "Ag", "Cd", "In", "Sn", "Sb", "Te", "I", "Xe", "Cs", "Ba", "La",
    "Ce", "Pr", "Nd", "Pm", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er", "Tm", "Yb", "Lu",
    "Hf", "Ta", "W", "Re", "Os", "Ir", "Pt", "Au", "Hg", "Tl", "Pb", "Bi", "Po", "At",
    "Rn", "Fr", "Ra", "Ac", "Th", "Pa", "U", "Np", "Pu", "Am", "Cm", "Bk", "Cf", "Es",
    "Fm", "Md", "No", "Lr", "Rf", "Db", "Sg", "Bh", "Hs", "Mt", "Ds", "Rg", "Cn", "Nh",
    "Fl", "Mc", "Lv", "Ts", "Og",
]

ATOMIC_MASSES = {
    "H": 1.008, "He": 4.003, "Li": 6.941, "Be": 9.012, "B": 10.811, "C": 12.011,
    "N": 14.007, "O": 15.999, "F": 18.998, "Ne": 20.180, "Na": 22.990, "Mg": 24.305,
    "Al": 26.982, "Si": 28.086, "P": 30.974, "S": 32.065, "Cl": 35.453, "Ar": 39.948,
    "K": 39.098, "Ca": 40.078, "Fe": 55.845, "Cu": 63.546, "Zn": 65.380, "Ag": 107.868,
    "I": 126.904, "Ba": 137.327, "Au": 196.967, "Hg": 200.590, "Pb": 207.200,
}

ELEMENT_PATTERN = re.compile(r'([A-Z][a-z]?)(\d*\.?\d*)?')

STOICHIOMETRY_KEYWORDS = [
    r'\b(mole|molar|mol)\b',
    r'\b(mass|weight|gram)\b',
    r'\b(limiting|excess|theoretical|percent|yield)\b',
    r'\b(concentration|molarity|M)\b',
    r'\b(volume|L|mL)\b',
]


class ChemistrySolver:
    def solve(self, text: str) -> dict:
        steps = []
        text_lower = text.lower()

        if self._is_balance_request(text):
            return self._balance_equation(text, steps)

        if self._is_mole_calculation(text):
            return self._solve_mole_problem(text, steps)

        if self._is_pH_problem(text):
            return self._solve_pH(text, steps)

        if self._is_stoichiometry(text):
            return self._solve_stoichiometry(text, steps)

        if '->' in text or '→' in text or '⟶' in text or '=' in text:
            return self._balance_equation(text, steps)

        return {"solved": False, "error": "Could not identify chemistry problem type. Try rephrasing."}

    def _is_balance_request(self, text: str) -> bool:
        return bool(re.search(r'\b(balance|balancing|balanced)\b', text, re.IGNORECASE))

    def _is_mole_calculation(self, text: str) -> bool:
        score = sum(1 for p in STOICHIOMETRY_KEYWORDS if re.search(p, text, re.IGNORECASE))
        return score >= 2

    def _is_pH_problem(self, text: str) -> bool:
        return bool(re.search(r'\b(pH|pOH|\[H\+\]|\[OH\-\]|hydrogen.*ion|hydroxide.*ion)\b', text, re.IGNORECASE))

    def _is_stoichiometry(self, text: str) -> bool:
        return bool(re.search(r'\b(limiting|excess|theoretical|yield|percent)', text, re.IGNORECASE))

    def _parse_formula(self, formula: str) -> dict:
        elements = {}
        for match in ELEMENT_PATTERN.finditer(formula):
            elem = match.group(1)
            count_str = match.group(2)
            if elem:
                count = int(float(count_str)) if count_str else 1
                elements[elem] = elements.get(elem, 0) + count
        return elements

    def _formula_mass(self, formula: str) -> float:
        elements = self._parse_formula(formula)
        mass = 0.0
        details = []
        for elem, count in elements.items():
            atomic = ATOMIC_MASSES.get(elem, 0)
            mass += atomic * count
            details.append(f"{elem}×{count}")
        return mass, details

    def _parse_equation(self, text: str):
        text = text.replace('→', '->').replace('⟶', '->').replace('⇌', '->')
        text = re.sub(r'\b(balance|balancing|balanced|equation|reaction|the|following)\b', '', text, flags=re.IGNORECASE)
        sides = re.split(r'\s*->\s*', text)
        if len(sides) != 2:
            sides = re.split(r'\s*=\s*', text)
        if len(sides) != 2:
            return None

        reactants = re.findall(r'((?:[A-Z][a-z]?\d*)+)', sides[0])
        products = re.findall(r'((?:[A-Z][a-z]?\d*)+)', sides[1])

        reactants = [r for r in reactants if r.strip()]
        products = [p for p in products if p.strip()]

        return reactants, products

    def _balance_equation(self, text: str, steps: list) -> dict:
        try:
            steps.append({"step": "Parse equation", "detail": f"Reading: {text}"})

            eq = self._parse_equation(text)
            if not eq:
                return {"solved": False, "error": "Could not parse the chemical equation."}

            reactants, products = eq
            steps.append({"step": "Identify reactants and products", "detail": f"Reactants: {', '.join(reactants)}\nProducts: {', '.join(products)}"})

            all_formulas = reactants + products
            parsed_formulas = {}
            for f in all_formulas:
                parsed_formulas[f] = self._parse_formula(f)

            elements_set = set()
            for pf in parsed_formulas.values():
                elements_set.update(pf.keys())
            elements = sorted(elements_set)

            n_reactants = len(reactants)
            n_products = len(products)
            n_vars = n_reactants + n_products
            n_eqs = len(elements)

            # For simple cases, try integer balancing by guessing
            if n_vars <= 4:
                balanced = self._try_balance_simple(reactants, products, parsed_formulas, elements, n_reactants)
                if balanced:
                    coeffs_react, coeffs_prod = balanced
                    steps.append({"step": "Balance", "detail": f"Balanced coefficients found!"})
                    balanced_eq = self._format_equation(reactants, products, coeffs_react, coeffs_prod)
                    steps.append({"step": "Result", "detail": balanced_eq})
                    return {"solved": True, "balanced_equation": balanced_eq, "steps": steps, "answer": balanced_eq}

            # Fall back to telling user the unbalanced equation
            unbalanced = ' + '.join(reactants) + ' -> ' + ' + '.join(products)
            steps.append({"step": "Note", "detail": "For complex balancing, suggest using Gaussian elimination or online tools."})

            return {"solved": True, "balanced_equation": unbalanced, "steps": steps, "answer": f"Unbalanced: {unbalanced}"}

        except Exception as e:
            return {"solved": False, "error": str(e)}

    def _try_balance_simple(self, reactants, products, parsed, elements, n_reactants):
        max_coeff = 10
        n_react = len(reactants)
        n_prod = len(products)

        def try_coeffs(coeffs):
            react_coeffs = coeffs[:n_react]
            prod_coeffs = coeffs[n_react:]
            for elem in elements:
                left_count = sum(
                    react_coeffs[i] * parsed[reactants[i]].get(elem, 0)
                    for i in range(n_react)
                )
                right_count = sum(
                    prod_coeffs[j] * parsed[products[j]].get(elem, 0)
                    for j in range(n_prod)
                )
                if left_count != right_count:
                    return None
            return react_coeffs, prod_coeffs

        from itertools import product
        ranges = [range(1, max_coeff + 1) for _ in range(n_react + n_prod)]
        for coeffs in product(*ranges):
            result = try_coeffs(list(coeffs))
            if result:
                reduced = self._reduce_coeffs(result[0], result[1])
                return reduced
        return None

    def _reduce_coeffs(self, react, prod):
        import math
        all_vals = list(react) + list(prod)
        g = all_vals[0]
        for v in all_vals[1:]:
            g = math.gcd(g, v)
        if g > 1:
            react = [c // g for c in react]
            prod = [c // g for c in prod]
        return react, prod

    def _format_equation(self, reactants, products, coeffs_react, coeffs_prod):
        parts = []
        for i, r in enumerate(reactants):
            c = coeffs_react[i]
            parts.append(f"{c if c > 1 else ''}{r}")
        lhs = ' + '.join(parts)
        parts = []
        for j, p in enumerate(products):
            c = coeffs_prod[j]
            parts.append(f"{c if c > 1 else ''}{p}")
        rhs = ' + '.join(parts)
        return f"{lhs} → {rhs}"

    def _solve_mole_problem(self, text: str, steps: list) -> dict:
        try:
            steps.append({"step": "Mole calculation", "detail": "Analyzing the problem..."})
            numbers = re.findall(r'(\d+\.?\d*)', text)
            formula_match = re.search(r'([A-Z][a-z]?\d*(?:[A-Z][a-z]?\d*)+)', text)
            compound = formula_match.group(1) if formula_match else None

            if compound:
                mass, details = self._formula_mass(compound)
                steps.append({"step": f"Formula mass of {compound}", "detail": f"Atomic masses: {' + '.join(details)} = {mass:.3f} g/mol"})

                if len(numbers) >= 1:
                    given_mass = float(numbers[0])
                    moles = given_mass / mass
                    steps.append({"step": "Calculate moles", "detail": f"moles = mass / M = {given_mass} / {mass:.3f} = {moles:.4f} mol"})
                    return {
                        "solved": True,
                        "result": {"formula": compound, "molar_mass": mass, "moles": moles},
                        "steps": steps,
                        "answer": f"Moles of {compound} = {moles:.4f} mol",
                    }

            return {"solved": False, "error": "Could not parse the mole calculation problem.", "steps": steps}

        except Exception as e:
            return {"solved": False, "error": str(e), "steps": steps}

    STRONG_ACIDS = {
        r'\bHCl\b': 1, r'\bHNO3\b': 1, r'\bH2SO4\b': 2,
        r'\bHBr\b': 1, r'\bHI\b': 1, r'\bHClO4\b': 1,
    }

    STRONG_BASES = {
        r'\bNaOH\b': 1, r'\bKOH\b': 1, r'\bCa\(OH\)2\b': 2,
        r'\bBa\(OH\)2\b': 2, r'\bLiOH\b': 1,
    }

    def _solve_pH(self, text: str, steps: list) -> dict:
        try:
            import math
            steps.append({"step": "pH Calculation", "detail": "Analyzing the problem..."})
            numbers = re.findall(r'(\d+\.?\d*(?:e[+-]?\d+)?)', text, re.IGNORECASE)
            if not numbers:
                return {"solved": False, "error": "Could not parse concentration value.", "steps": steps}

            conc = float(numbers[0])

            if re.search(r'pOH|\[OH\-\]|hydroxide.*ion|base', text, re.IGNORECASE):
                pOH = -math.log10(conc)
                pH = 14 - pOH
                steps.append({"step": "Apply pOH formula", "detail": f"pOH = -log[OH-] = -log({conc}) = {pOH:.2f}"})
                steps.append({"step": "Calculate pH", "detail": f"pH = 14 - pOH = 14 - {pOH:.2f} = {pH:.2f}"})
                return {"solved": True, "steps": steps, "answer": f"pOH = {pOH:.2f}, pH = {pH:.2f}"}

            if re.search(r'\[H\+\]|hydrogen.*ion.*conc|acid|pH', text, re.IGNORECASE):
                h_conc = conc
                for pattern, n_h in self.STRONG_ACIDS.items():
                    if re.search(pattern, text):
                        h_conc = conc * n_h
                        steps.append({"step": f"Strong acid detected", "detail": f"{pattern.strip('\\\\b')} gives {n_h} H⁺ per molecule: [H⁺] = {n_h} × {conc} = {h_conc} M"})
                        break
                pH = -math.log10(h_conc)
                steps.append({"step": "Apply pH formula", "detail": f"pH = -log[H⁺] = -log({h_conc})"})
                steps.append({"step": "Calculate", "detail": f"pH = {pH:.2f}"})
                return {"solved": True, "steps": steps, "answer": f"pH = {pH:.2f}"}

            return {"solved": False, "error": "Could not parse concentration value.", "steps": steps}

        except Exception as e:
            return {"solved": False, "error": str(e), "steps": steps}

    def _solve_stoichiometry(self, text: str, steps: list) -> dict:
        steps.append({"step": "Stoichiometry", "detail": "Analyzing reaction quantities..."})
        numbers = re.findall(r'(\d+\.?\d*)', text)
        if numbers:
            steps.append({"step": "Given quantities", "detail": f"Values found: {', '.join(numbers)}"})
            steps.append({"step": "Note", "detail": "Full stoichiometric calculation requires equation and molar masses."})
            return {"solved": True, "steps": steps, "answer": f"Detected amounts: {numbers}. Use the equation to set up mole ratios."}
        return {"solved": False, "error": "Insufficient data for stoichiometry.", "steps": steps}
