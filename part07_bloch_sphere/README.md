# Part 7 · The Bloch sphere

| Script | What it shows | Output |
|---|---|---|
| `bloch7.py` | The state at θ = 60°, φ = 45° and its Bloch vector n = (sin θ cos φ, sin θ sin φ, cos θ) · \|ψ⟩⟨ψ\| = (I + n·σ)/2 · purity · mixed states sit inside the ball · the spin route (eigenvector of S·n) · opposite points are orthogonal · a global phase changes nothing · tomography on the Aer simulator (X, Y, Z, 1000 shots each) | [`bloch7_out.txt`](bloch7_out.txt) |
| `bloch_ibm.py` | The same state on a **real IBM quantum computer** (ibm_fez): the measured arrow is shorter than 1, so a real qubit sits INSIDE the sphere | [`bloch_ibm_out.txt`](bloch_ibm_out.txt) |

Run: `python bloch7.py`

`bloch_ibm.py` needs a free IBM Quantum account (Open Plan) and `pip install qiskit-ibm-runtime`. Save your own API key once with
`QiskitRuntimeService.save_account(channel="ibm_quantum_platform", token="<your key>", instance="<your CRN>")` – never put a key in the script.
A real machine is noisy, so your counts will differ a little from ours.
