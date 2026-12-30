"""Replace both checks when changing the sample questions."""
import sympy as sp
import numpy as np

x = sp.Symbol("x", real=True)
domain = sp.Interval.Lopen(0, 2)
actual = sp.calculus.util.function_range(x**2, x, domain)
assert actual == sp.Interval.Lopen(0, 4)
grid = np.linspace(0, 2, 10001)[1:]
values = grid**2
assert np.all(values > 0) and values.max() == 4
assert 0 not in domain and sp.limit(x**2, x, 0, dir="+") == 0
print("A1 SymPy:", actual, "NumPy:", values.min(), values.max())
assert 4 + 3 + 4 + 3 == 14
print("A2 perimeter: 14")
