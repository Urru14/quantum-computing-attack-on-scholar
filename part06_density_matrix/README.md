# Part 6 · The density matrix

| Script | What it shows | Output |
|---|---|---|
| `density.py` | ρ = \|ψ⟩⟨ψ\| for a pure state · averages as Tr(ρA) · Tr ρ = 1, ρ† = ρ · a coin-flip mixture vs the superposition \|+⟩ (same Z statistics, different X statistics, on the Aer density-matrix simulator) · the Bell state as a density matrix and its half, ρ₁ = Tr₂ ρ = I/2 · purity · worked examples | [`density_out.txt`](density_out.txt) |
| `half_ibm.py` | Half of a Bell pair on a **real IBM quantum computer** (ibm_fez): measure only qubit A in X, Y and Z, 1000 shots each – all three averages near 0, as ρ_A = I/2 says | [`half_ibm_out.txt`](half_ibm_out.txt) |

Run: `python density.py`

`half_ibm.py` needs a free IBM Quantum account (Open Plan) and `pip install qiskit-ibm-runtime`. Save your own API key once with
`QiskitRuntimeService.save_account(channel="ibm_quantum_platform", token="<your key>", instance="<your CRN>")` – never put a key in the script.
A real machine is noisy, so your counts will differ a little from ours.
