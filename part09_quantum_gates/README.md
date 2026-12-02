# Part 9 · Meet the gates: Pauli X Y Z, Hadamard, √NOT, S and T

| Script | What it shows | Output |
|---|---|---|
| `gates9.py` | A: every gate is unitary (U U† = I) and its determinant · B: what each gate does; H² = I, so Hadamard is not √NOT; the real √NOT (Qiskit's SX gate) squares to X · C: H on every qubit = a random number generator (3 qubits, 8000 shots, χ² test) · D: Rz vs the phase gate P(φ), S = P(π/2), T = P(π/4), T² = S, S² = Z, T⁸ = I · E: Rz and P differ only by a global phase · F: X is not a universal NOT, exact and on the Aer simulator | [`gates9_out.txt`](gates9_out.txt) |

Run: `python gates9.py` (simulator only, seed 2026).
