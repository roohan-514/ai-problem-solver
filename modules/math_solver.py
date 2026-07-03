import re
import sympy as sp
from sympy import symbols, Eq, solve, simplify, expand, factor, diff, integrate, limit, oo, sqrt, sin, cos, tan, log, ln, exp, pi, Rational, Integer, Float, latex, N


class MathSolver:
    def solve(self, text: str) -> dict:
        steps = []
        parsed = self._parse(text)
        if not parsed:
            return {"solved": False, "error": "Could not parse the mathematical expression."}

        steps.append({"step": "Parse input", "detail": f"Recognized: {parsed['expression_str']}"})

        result = None
        problem_type = parsed.get("type", "equation")

        if problem_type == "equation":
            result = self._solve_equation(parsed, steps)
        elif problem_type == "expression":
            result = self._evaluate_expression(parsed, steps)
        elif problem_type == "derivative":
            result = self._compute_derivative(parsed, steps)
        elif problem_type == "integral":
            result = self._compute_integral(parsed, steps)
        elif problem_type == "limit":
            result = self._compute_limit(parsed, steps)
        elif problem_type == "simplify":
            result = self._compute_simplify(parsed, steps)
        elif problem_type == "system":
            result = self._solve_system(parsed, steps)
        else:
            result = self._solve_equation(parsed, steps)

        return {
            "solved": result["solved"],
            "problem_type": problem_type,
            "steps": steps,
            "result": result.get("result"),
            "answer": result.get("answer"),
            "latex": result.get("latex"),
            "error": result.get("error"),
        }

    def _parse(self, text: str) -> dict:
        text = text.strip()
        text = re.sub(r'\s+', ' ', text)

        clean = text.lower()

        is_derivative = False
        is_integral = False
        is_limit = False
        is_simplify = False
        is_system = False

        if re.search(r'\b(differentiate|derivative|dy/dx|d/dx|f\'\s*\(|f′)', clean):
            is_derivative = True
        if re.search(r'\b(integrate|integral|∫|indefinite|definite)', clean):
            is_integral = True
        if re.search(r'\b(limit|lim\s*)', clean):
            is_limit = True
        if re.search(r'\b(simplify|expand|factor)\b', clean):
            is_simplify = True
        if re.search(r'(x\s*[,;]\s*y|system|simultaneous)', clean) and re.search(r'[=].*[,;].*[=]', text):
            is_system = True

        expr_str = self._normalize_expression(text)

        try:
            if is_derivative:
                return self._parse_derivative(text, expr_str)
            elif is_integral:
                return self._parse_integral(text, expr_str)
            elif is_limit:
                return self._parse_limit(text, expr_str)
            elif is_simplify:
                return {"type": "simplify", "expression_str": expr_str}
            elif is_system:
                return self._parse_system(text, expr_str)
            else:
                return self._parse_general(text, expr_str)
        except Exception as e:
            return {"type": "equation", "expression_str": expr_str, "raw": text}

    def _normalize_expression(self, text: str) -> str:
        text = re.sub(r'\b(evaluate|solve|find|the|value of|expression|equation|function|of)\b', '', text, flags=re.IGNORECASE)
        text = re.sub(r'\b(for|with|respect|to|over|from|to|using|method)\b', '', text, flags=re.IGNORECASE)
        text = re.sub(r'\bd[xy]\b', '', text, flags=re.IGNORECASE)
        text = re.sub(r'\*{2}', '**', text)
        text = re.sub(r'\^', '**', text)
        text = re.sub(r'[×⋅]', '*', text)
        text = re.sub(r'π', 'pi', text)
        text = re.sub(r'∞', 'oo', text)
        text = re.sub(r'(\d)([a-zA-Z\(])', r'\1*\2', text)
        text = re.sub(r'([a-zA-Z\)])(\d)', r'\1*\2', text)
        text = re.sub(r'\)\(', ')*(', text)
        text = re.sub(r'[.?!;:]+$', '', text)
        text = text.strip()
        return text

    def _parse_derivative(self, text: str, expr_str: str) -> dict:
        match = re.search(r'(?:d/dx|derivative|differentiate)\s*[\(:\s]*([^)]+?)(?:\s*\)?\s*$|,\s*(\w+))', text, re.IGNORECASE)
        if match:
            inner = match.group(1)
            inner = self._normalize_expression(inner)
            return {"type": "derivative", "expression_str": inner, "var": "x"}
        parts = re.split(r'\bwith respect to\b', text, flags=re.IGNORECASE)
        if len(parts) > 1:
            var = parts[-1].strip().split()[0] if parts[-1].strip() else 'x'
            expr_part = parts[0]
            expr_part = re.sub(r'(?:d/dx|derivative|differentiate)\s*', '', expr_part, flags=re.IGNORECASE)
            expr_part = self._normalize_expression(expr_part)
            return {"type": "derivative", "expression_str": expr_part, "var": var}
        expr_clean = re.sub(r'(?:d/dx|derivative|differentiate)\s*', '', expr_str, flags=re.IGNORECASE)
        return {"type": "derivative", "expression_str": expr_clean, "var": "x"}

    def _parse_integral(self, text: str, expr_str: str) -> dict:
        match = re.search(r'∫\s*([^\d]+?)(?:\s*d\w+|\s*$)', text)
        if match:
            return {"type": "integral", "expression_str": match.group(1).strip(), "var": "x"}
        parts = re.split(r'\b(with respect to|d[wx])\b', text, flags=re.IGNORECASE)
        if len(parts) > 1:
            var = parts[-1].strip()[-1] if parts[-1].strip() else 'x'
            expr_part = re.sub(r'(?:integrate|integral|∫)\s*', '', parts[0], flags=re.IGNORECASE)
            expr_part = self._normalize_expression(expr_part)
            return {"type": "integral", "expression_str": expr_part, "var": var}
        expr_clean = re.sub(r'(?:integrate|integral|∫)\s*', '', expr_str, flags=re.IGNORECASE)
        return {"type": "integral", "expression_str": expr_clean, "var": "x"}

    def _parse_limit(self, text: str, expr_str: str) -> dict:
        match = re.search(r'lim\s*\[?([^\]]+?)\]?\s*(?:as|->|→)\s*(\w+)\s*(?:->|→|to)\s*([\w∞-]+)', text, re.IGNORECASE)
        if match:
            return {
                "type": "limit",
                "expression_str": match.group(1).strip(),
                "var": match.group(2).strip(),
                "approach": match.group(3).strip(),
            }
        match = re.search(r'lim\s*[\(]?([^,)]+?)[\),]\s*(\w+)\s*[,→]\s*([\w∞-]+)', text, re.IGNORECASE)
        if match:
            return {
                "type": "limit",
                "expression_str": match.group(1).strip(),
                "var": match.group(2).strip(),
                "approach": match.group(3).strip(),
            }
        expr_clean = re.sub(r'(?:limit|lim)\s*', '', expr_str, flags=re.IGNORECASE)
        return {"type": "limit", "expression_str": expr_clean, "var": "x", "approach": "0"}

    def _parse_system(self, text: str, expr_str: str) -> dict:
        eq_parts = re.split(r'[,;]\s*(?=[^=]+=)', expr_str)
        if len(eq_parts) < 2:
            eq_parts = re.split(r'(?:and|,)\s*', expr_str)
        eq_parts = [e.strip() for e in eq_parts if '=' in e]
        return {"type": "system", "equations": eq_parts}

    def _parse_general(self, text: str, expr_str: str) -> dict:
        has_equals = '=' in expr_str
        if has_equals:
            return {"type": "equation", "expression_str": expr_str}
        else:
            return {"type": "expression", "expression_str": expr_str}

    def _solve_equation(self, parsed: dict, steps: list) -> dict:
        try:
            expr_str = parsed["expression_str"]
            if '=' in expr_str:
                left, right = expr_str.split('=', 1)
                x = symbols('x')
                left_expr = sp.sympify(left.strip())
                right_expr = sp.sympify(right.strip())
                equation = Eq(left_expr, right_expr)
                eq_check = sp.simplify(left_expr - right_expr)
                if eq_check == 0:
                    steps.append({"step": "Form equation", "detail": f"{latex(left_expr)} = {latex(right_expr)}"})
                    steps.append({"step": "Identity", "detail": "This is an identity — true for all x."})
                    return {"solved": True, "result": "all x", "answer": "All real numbers (identity)", "latex": ""}
                if eq_check.is_constant():
                    steps.append({"step": "Form equation", "detail": f"{latex(left_expr)} = {latex(right_expr)}"})
                    steps.append({"step": "Evaluate", "detail": f"Simplifies to {latex(eq_check)} = 0, which is impossible."})
                    return {"solved": True, "result": None, "answer": "No solution (contradiction)", "latex": ""}
                equation = Eq(left_expr, right_expr)
                steps.append({"step": "Form equation", "detail": f"{latex(left_expr)} = {latex(right_expr)}"})
                solutions = solve(equation, x)
                steps.append({"step": "Solve", "detail": f"Use algebraic methods..."})
                if solutions:
                    result = solutions
                    answer = f"x = {', '.join(str(s) for s in solutions)}"
                    result_latex = latex(solutions)
                else:
                    result = None
                    answer = "No real solutions found"
                    result_latex = ""
            else:
                x = symbols('x')
                expr = sp.sympify(expr_str)
                equation = Eq(expr, 0)
                steps.append({"step": "Set equal to zero", "detail": f"{latex(expr)} = 0"})
                solutions = solve(equation, x)
                if solutions:
                    result = solutions
                    answer = f"x = {', '.join(str(s) for s in solutions)}"
                    result_latex = latex(solutions)
                else:
                    result = None
                    answer = "No real solutions found"
                    result_latex = ""

            return {"solved": True, "result": result, "answer": answer, "latex": result_latex}
        except Exception as e:
            return {"solved": False, "error": str(e)}

    def _evaluate_expression(self, parsed: dict, steps: list) -> dict:
        try:
            expr_str = parsed["expression_str"]
            x = symbols('x')
            expr = sp.sympify(expr_str)
            steps.append({"step": "Simplify", "detail": f"Expression: {latex(expr)}"})
            simplified = simplify(expr)
            steps.append({"step": "Result", "detail": f"Simplified: {latex(simplified)}"})
            return {"solved": True, "result": simplified, "answer": str(simplified), "latex": latex(simplified)}
        except Exception as e:
            return {"solved": False, "error": str(e)}

    def _compute_derivative(self, parsed: dict, steps: list) -> dict:
        try:
            expr_str = parsed["expression_str"]
            var_name = parsed.get("var", "x")
            var = symbols(var_name)
            expr = sp.sympify(expr_str)
            steps.append({"step": "Original function", "detail": f"f({var_name}) = {latex(expr)}"})
            steps.append({"step": "Apply differentiation rules", "detail": f"Using power rule, chain rule, etc."})
            result = diff(expr, var)
            steps.append({"step": "Derivative", "detail": f"f'({var_name}) = {latex(result)}"})
            simplified = simplify(result)
            if simplified != result:
                steps.append({"step": "Simplify", "detail": f"Simplified: f'({var_name}) = {latex(simplified)}"})
            return {"solved": True, "result": simplified, "answer": str(simplified), "latex": latex(simplified)}
        except Exception as e:
            return {"solved": False, "error": str(e)}

    def _compute_integral(self, parsed: dict, steps: list) -> dict:
        try:
            expr_str = parsed["expression_str"]
            var_name = parsed.get("var", "x")
            var = symbols(var_name)
            expr = sp.sympify(expr_str)
            steps.append({"step": "Integrand", "detail": f"∫ {latex(expr)} d{var_name}"})
            steps.append({"step": "Apply integration rules", "detail": f"Using power rule, substitution, etc."})
            result = integrate(expr, var)
            steps.append({"step": "Integral", "detail": f"∫ {latex(expr)} d{var_name} = {latex(result)} + C"})
            simplified = simplify(result)
            if simplified != result:
                steps.append({"step": "Simplify", "detail": f"Simplified: {latex(simplified)} + C"})
            return {
                "solved": True,
                "result": simplified,
                "answer": f"{str(simplified)} + C",
                "latex": f"{latex(simplified)} + C",
            }
        except Exception as e:
            return {"solved": False, "error": str(e)}

    def _compute_limit(self, parsed: dict, steps: list) -> dict:
        try:
            expr_str = parsed["expression_str"]
            var_name = parsed.get("var", "x")
            approach = parsed.get("approach", "0")
            var = symbols(var_name)
            expr = sp.sympify(expr_str)

            approach_val = oo if approach in ['∞', 'inf', 'infinity'] else sp.sympify(approach)

            steps.append({"step": "Limit expression", "detail": f"lim_{{{var_name}→{approach}}} {latex(expr)}"})
            steps.append({"step": "Evaluate", "detail": f"Computing limit..."})
            result = limit(expr, var, approach_val)
            steps.append({"step": "Result", "detail": f"lim_{{{var_name}→{approach}}} {latex(expr)} = {latex(result)}"})
            return {"solved": True, "result": result, "answer": str(result), "latex": latex(result)}
        except Exception as e:
            return {"solved": False, "error": str(e)}

    def _compute_simplify(self, parsed: dict, steps: list) -> dict:
        try:
            expr_str = parsed["expression_str"]
            lower = expr_str.lower()
            expr = sp.sympify(expr_str)
            steps.append({"step": "Original", "detail": f"Expression: {latex(expr)}"})

            if 'factor' in lower:
                steps.append({"step": "Method", "detail": "Factoring expression..."})
                result = factor(expr)
            elif 'expand' in lower:
                steps.append({"step": "Method", "detail": "Expanding expression..."})
                result = expand(expr)
            else:
                steps.append({"step": "Method", "detail": "Simplifying expression..."})
                result = simplify(expr)

            steps.append({"step": "Result", "detail": f"{latex(result)}"})
            return {"solved": True, "result": result, "answer": str(result), "latex": latex(result)}
        except Exception as e:
            return {"solved": False, "error": str(e)}

    def _solve_system(self, parsed: dict, steps: list) -> dict:
        try:
            eq_strings = parsed["equations"]
            steps.append({"step": "Parse system", "detail": f"Detected {len(eq_strings)} equations"})
            x, y = symbols('x y')
            equations = []
            for eq_str in eq_strings:
                left, right = eq_str.split('=', 1)
                left_expr = sp.sympify(left.strip())
                right_expr = sp.sympify(right.strip())
                equations.append(Eq(left_expr, right_expr))
            for i, eq in enumerate(equations):
                steps.append({"step": f"Equation {i+1}", "detail": latex(eq)})
            solution = solve(equations, (x, y), dict=True)
            if solution:
                steps.append({"step": "Solve", "detail": "Using substitution/elimination..."})
                result = solution[0]
                answer = f"x = {result[x]}, y = {result[y]}"
                steps.append({"step": "Solution", "detail": f"x = {latex(result[x])}, y = {latex(result[y])}"})
                return {"solved": True, "result": result, "answer": answer, "latex": latex(result)}
            else:
                return {"solved": False, "error": "No solution found"}
        except Exception as e:
            return {"solved": False, "error": str(e)}
