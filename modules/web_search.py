import re
import warnings
warnings.filterwarnings("ignore", category=RuntimeWarning, message=".*duckduckgo_search.*")
try:
    from ddgs import DDGS
except ImportError:
    from duckduckgo_search import DDGS


FORMULA_KNOWLEDGE = {
    "math": {
        "keywords": ["solve", "equation", "derivative", "integral", "limit", "algebra", "calculus", "quadratic"],
        "sites": ["wolframalpha", "symbolab", "khanacademy", "math.stackexchange"],
    },
    "physics": {
        "keywords": ["force", "kinematics", "energy", "ohms law", "wave", "physics formula"],
        "sites": ["physicsclassroom", "khanacademy", "byjus", "britannica"],
    },
    "chemistry": {
        "keywords": ["chemical equation", "mole", "pH", "stoichiometry", "chemistry formula"],
        "sites": ["chemguide", "khanacademy", "byjus", "britannica"],
    },
}


class WebSearch:
    def __init__(self):
        self._ddgs = DDGS()

    def search_formulas(self, problem_type: str, problem_text: str, max_results: int = 3) -> list:
        query = self._build_query(problem_type, problem_text)
        results = []
        try:
            raw = list(self._ddgs.text(query, max_results=max_results))
            for r in raw:
                results.append({
                    "title": r.get("title", ""),
                    "body": r.get("body", ""),
                    "href": r.get("href", ""),
                })
        except Exception:
            pass

        if not results:
            backup = self._build_backup_query(problem_type, problem_text)
            try:
                raw = list(self._ddgs.text(backup, max_results=max_results))
                for r in raw:
                    results.append({
                        "title": r.get("title", ""),
                        "body": r.get("body", ""),
                        "href": r.get("href", ""),
                    })
            except Exception:
                pass

        return results

    def _build_query(self, problem_type: str, problem_text: str) -> str:
        words = re.findall(r'\b\w+\b', problem_text.lower())
        important = [w for w in words if len(w) > 2 and w not in
                     {"the", "and", "for", "are", "has", "had", "was", "not", "but", "its", "all", "can", "find", "solve", "what", "with", "that", "this", "from"}]
        important = important[:6]

        info = FORMULA_KNOWLEDGE.get(problem_type, {})
        site = ""
        if info.get("sites"):
            site = info["sites"][0]

        if problem_type == "math":
            if re.search(r'(derivative|differentiate)', problem_text, re.IGNORECASE):
                return f"derivative rules formula {problem_text} site:{site}" if site else f"derivative rules {problem_text}"
            if re.search(r'(integral|integrate)', problem_text, re.IGNORECASE):
                return f"integral rules formula {problem_text} site:{site}" if site else f"integral rules {problem_text}"
            if re.search(r'=', problem_text):
                return f"solve equation {problem_text} step by step site:{site}" if site else f"solve {problem_text} step by step"
            return f"{' '.join(important)} formula method site:{site}" if site else f"{' '.join(important)} formula method"

        if problem_type == "physics":
            if re.search(r'(force|newton)', problem_text, re.IGNORECASE):
                return f"Newton's second law formula F=ma examples site:{site}" if site else "Newton's second law formula F=ma examples"
            if re.search(r'(energy|kinetic|potential)', problem_text, re.IGNORECASE):
                return f"kinetic potential energy formula examples site:{site}" if site else "kinetic potential energy formula examples"
            if re.search(r'(ohms|voltage|current|resistance)', problem_text, re.IGNORECASE):
                return f"Ohm's law formula V=IR examples site:{site}" if site else "Ohm's law formula V=IR examples"
            return f"{' '.join(important)} physics formula examples" if important else "physics formula examples"

        if problem_type == "chemistry":
            if re.search(r'(balance|equation)', problem_text, re.IGNORECASE):
                return f"balance chemical equation method examples site:{site}" if site else "balance chemical equation method examples"
            if re.search(r'(pH|acid|base)', problem_text, re.IGNORECASE):
                return f"pH calculation formula strong acid site:{site}" if site else "pH calculation formula strong acid"
            if re.search(r'(mole|molar)', problem_text, re.IGNORECASE):
                return f"mole calculation formula chemistry site:{site}" if site else "mole calculation formula chemistry"
            return f"{' '.join(important)} chemistry formula examples" if important else "chemistry formula examples"

        return f"{' '.join(important)} {' '.join(info.get('keywords', []))}"

    def _build_backup_query(self, problem_type: str, problem_text: str) -> str:
        words = re.findall(r'\b\w+\b', problem_text.lower())
        important = [w for w in words if len(w) > 3]
        important = important[:4]
        return f"{' '.join(important)} {problem_type} tutorial"

    def extract_formulas(self, results: list) -> list:
        formulas = []
        for r in results:
            body = r.get("body", "")
            matches = re.findall(r'([A-Za-z]+\s*=\s*[A-Za-z0-9+\-*/^()\s]+)', body)
            formulas.extend(matches)
        return formulas[:5]


def search_problem(problem_type: str, problem_text: str) -> dict:
    searcher = WebSearch()
    results = searcher.search_formulas(problem_type, problem_text)
    return {
        "results": results,
        "count": len(results),
    }
