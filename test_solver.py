import sys, os
os.environ["PYTHONIOENCODING"] = "utf-8"
sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # type: ignore
sys.path.insert(0, '.')
from modules.solver import ProblemSolver
solver = ProblemSolver()
tests = [
    'A force of 20 N acts on a 5 kg mass. Find the acceleration.',
    'x**2 + 5*x + 6 = 0',
    'Balance H2 + O2 -> H2O',
    'What is the weather today?',
    'Differentiate x**3 + 2*x**2 - 5*x + 1',
    'Find the pH of 0.001 M HCl',
    'Calculate kinetic energy of a 2 kg object moving at 3 m/s',
    'Evaluate integral of 2x dx',
]
for t in tests:
    result = solver.solve(t)
    ans = result['solution'].get('answer') or result['solution'].get('error') or ''
    print(f"[{result['type']:>10}] solved={result['solved']} | {ans[:80]}")
