import re


class Explainer:
    def __init__(self):
        self._openai_client = None

    def _get_openai_client(self):
        if self._openai_client is None:
            try:
                from openai import OpenAI
                self._openai_client = OpenAI()
            except ImportError:
                pass
        return self._openai_client

    def generate_explanation(self, problem_type: str, problem_text: str, solution: dict) -> dict:
        if self._get_openai_client():
            return self._generate_with_llm(problem_type, problem_text, solution)
        return self._generate_template(problem_type, problem_text, solution)

    def _generate_with_llm(self, problem_type: str, problem_text: str, solution: dict) -> dict:
        try:
            client = self._get_openai_client()
            prompt = f"""You are a physics, chemistry, and math tutor. 

Problem type: {problem_type}
Problem: {problem_text}
Solution data: {solution}

Explain the solution step by step in a clear, educational way suitable for a high school student. 
Include:
1. What the problem is asking
2. Which concepts/formulas apply
3. Step-by-step working
4. Final answer

Keep it concise but thorough. Use markdown for formatting."""
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=1000,
            )
            explanation = response.choices[0].message.content
            return {"explanation": explanation, "source": "llm"}
        except Exception:
            return self._generate_template(problem_type, problem_text, solution)

    def _generate_template(self, problem_type: str, problem_text: str, solution: dict) -> dict:
        explanation_parts = []

        # Step 1: Problem identification
        explanation_parts.append(f"**Problem Type:** {problem_type.upper()}")
        explanation_parts.append("")
        explanation_parts.append(f"**Problem:** {problem_text}")
        explanation_parts.append("")

        if not solution.get("solved"):
            explanation_parts.append("**Status:** Could not solve automatically.")
            if solution.get("error"):
                explanation_parts.append(f"**Reason:** {solution['error']}")
            return {"explanation": "\n".join(explanation_parts), "source": "template"}

        explanation_parts.append("**Solution Steps:**")
        explanation_parts.append("")

        steps = solution.get("steps", [])
        for i, step in enumerate(steps, 1):
            detail = step.get("detail", "")
            explanation_parts.append(f"**Step {i}:** {step.get('step', '')}")
            explanation_parts.append(f"  {detail}")
            explanation_parts.append("")

        answer = solution.get("answer")
        if answer:
            explanation_parts.append("**Final Answer:**")
            explanation_parts.append(f"  {answer}")

        if problem_type == "physics":
            formula = solution.get("formula")
            if formula:
                explanation_parts.append("")
                explanation_parts.append(f"**Formula Used:** {formula}")

        return {"explanation": "\n".join(explanation_parts), "source": "template"}


def generate_explanation(problem_type: str, problem_text: str, solution: dict) -> str:
    explainer = Explainer()
    result = explainer.generate_explanation(problem_type, problem_text, solution)
    return result["explanation"]
