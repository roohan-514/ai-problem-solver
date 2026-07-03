from modules.classifier import classify_problem
from modules.math_solver import MathSolver
from modules.physics_solver import PhysicsSolver
from modules.chemistry_solver import ChemistrySolver
from modules.explainer import generate_explanation


class ProblemSolver:
    def __init__(self):
        self.math = MathSolver()
        self.physics = PhysicsSolver()
        self.chemistry = ChemistrySolver()

    def solve(self, text: str) -> dict:
        if not text or not text.strip():
            return {"solved": False, "error": "No input provided."}

        classification = classify_problem(text)
        problem_type = classification["type"]

        if problem_type == "math":
            solution = self.math.solve(text)
        elif problem_type == "physics":
            solution = self.physics.solve(text)
        elif problem_type == "chemistry":
            solution = self.chemistry.solve(text)
        else:
            solution = {"solved": False, "error": "Could not classify the problem type. Try math, physics, or chemistry problems."}

        explanation = generate_explanation(problem_type, text, solution)

        return {
            "solved": solution.get("solved", False),
            "type": problem_type,
            "classification": classification,
            "solution": solution,
            "explanation": explanation,
        }


def solve_problem(text: str) -> dict:
    solver = ProblemSolver()
    return solver.solve(text)
