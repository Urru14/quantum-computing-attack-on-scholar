# Part 8 · Every gate is a rotation

| Script | What it shows | Output |
|---|---|---|
| `rot8.py` | A: turning the axes by 60° in n small steps → the exact rotation (error drops 10× for every 10× more steps) · B: the same for spin, (1 − iσ_zθ/2n)ⁿ → e^(−iσ_zθ/2) · C: e^(−iσ·nθ/2) = I cos(θ/2) − iσ·n sin(θ/2), checked on 1000 random axes and angles · D: X = i R_x(π), checked against Qiskit's RXGate; Y, Z and Hadamard the same way · E: a full turn gives −I, two full turns +I · F: the arrow turns like a real 3D arrow (Rodrigues), exact and on the Aer simulator | [`rot8_out.txt`](rot8_out.txt) |

Run: `python rot8.py` (simulator only, seed 2026).
