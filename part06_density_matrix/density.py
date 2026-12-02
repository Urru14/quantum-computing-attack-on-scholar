import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import DensityMatrix, Statevector, partial_trace
from qiskit_aer import AerSimulator
np.set_printoptions(precision=4, suppress=True)
ket = lambda *v: np.array(v, dtype=complex).reshape(-1, 1)
X = np.array([[0, 1], [1, 0]], dtype=complex); Z = np.array([[1, 0], [0, -1]], dtype=complex)
Y = np.array([[0, -1j], [1j, 0]])
show = lambda m: np.round(m.real, 4) + 0

# a pure state: rho = |psi><psi|
psi = ket(1, 2) / np.sqrt(5)
rho = psi @ psi.conj().T
print("psi = (1, 2)/sqrt5   rho = |psi><psi| =\n", show(rho * 5), " / 5")
print("<sigma_x> = <psi|X|psi> =", round((psi.conj().T @ X @ psi).real.item(), 4), "   Tr(rho X) =", round(np.trace(rho @ X).real, 4))
plus = ket(1, 1) / np.sqrt(2)
rp = plus @ plus.conj().T
print("|+><+| =", show(rp * 2).tolist(), "/2    <sigma_z> = Tr(rho Z) =", round(np.trace(rp @ Z).real, 4))
print("Tr(rho) =", round(np.trace(rho).real, 4), "  rho^dagger = rho :", np.allclose(rho, rho.conj().T),
      "  eigenvalues:", np.round(np.linalg.eigvalsh(rho), 4) + 0)

# a coin-flip mixture vs the superposition |+>: same Z statistics, different X statistics
mix = 0.5 * ket(1, 0) @ ket(1, 0).conj().T + 0.5 * ket(0, 1) @ ket(0, 1).conj().T
for name, r in (("|+><+|", rp), ("mixture 1/2|0><0| + 1/2|1><1|", mix)):
    print(f"{name:32s} P(0) = {np.trace(r @ np.diag([1, 0])).real:.2f}   <X> = {np.trace(r @ X).real:.2f}   purity Tr(rho^2) = {np.trace(r @ r).real:.2f}")

# a real run (Aer, density-matrix simulator): measure both in the X basis
sim = AerSimulator(method="density_matrix", seed_simulator=2026)
qa = QuantumCircuit(1, 1); qa.h(0); qa.h(0); qa.measure(0, 0)                     # |+>, then H to read the X basis
counts_plus = sim.run(qa, shots=1000).result().get_counts()
rng = np.random.default_rng(2026)
flips = rng.integers(0, 2, 1000)                                                   # the mixture: a hidden coin per shot
qb0 = QuantumCircuit(1, 1); qb0.h(0); qb0.measure(0, 0)                            # |0>, read in X
qb1 = QuantumCircuit(1, 1); qb1.x(0); qb1.h(0); qb1.measure(0, 0)                  # |1>, read in X
n1 = int(flips.sum())
c0 = sim.run(qb0, shots=1000 - n1).result().get_counts(); c1 = sim.run(qb1, shots=n1).result().get_counts()
counts_mix = {k: c0.get(k, 0) + c1.get(k, 0) for k in ("0", "1")}
print("X-basis, 1000 shots:  |+>  ->", {"+": counts_plus.get("0", 0), "-": counts_plus.get("1", 0)},
      "   mixture ->", {"+": counts_mix["0"], "-": counts_mix["1"]})

# the Bell state as a density matrix, and half of it
qc = QuantumCircuit(2); qc.h(0); qc.cx(0, 1)
b = Statevector(qc)
rb = DensityMatrix(b).data
print("rho(B00) = |B00><B00| =\n", show(rb * 2), " / 2      purity =", round(np.trace(rb @ rb).real, 4))
rA = partial_trace(DensityMatrix(b), [0]).data           # trace out the 2nd qubit (notes order) = Qiskit qubit 0, the right-most digit
print("rho_1 = Tr_2(rho) =", show(rA).tolist(), "= I/2    purity =", round(np.trace(rA @ rA).real, 4))
print("half of a Bell pair: <X> =", round(np.trace(rA @ X).real, 4), " <Y> =", round(np.trace(rA @ Y).real, 4),
      " <Z> =", round(np.trace(rA @ Z).real, 4))

# more by hand: <sigma_z> on the first state, a pure |0> as rho, an uneven mixture, and a product state's half
print("Ex 1:  <sigma_z> = Tr(rho Z) =", round(np.trace(rho @ Z).real, 4), "   (1 - 4)/5")
z = ket(1, 0)
print("|0><0| =", show(z @ z.conj().T).tolist(), "  (a projector)")
m9 = 0.9 * ket(1, 0) @ ket(1, 0).conj().T + 0.1 * ket(0, 1) @ ket(0, 1).conj().T
print("0.9|0><0| + 0.1|1><1|:  purity =", round(np.trace(m9 @ m9).real, 4), "  P(0) =", round(m9[0, 0].real, 2))
pq = QuantumCircuit(2); pq.h(1)                                                    # |+> (x) |0>  (notes order: qubit 1 = left)
rP = partial_trace(DensityMatrix(Statevector(pq)), [0]).data
print("product |+>(x)|0>:  rho_1 =", show(rP).tolist(), "  purity =", round(np.trace(rP @ rP).real, 4), " -> pure, not entangled")
print("measurement with rho:  P(0) = Tr(M0 rho) for B00's half =", round(np.trace(np.diag([1, 0]) @ rA).real, 4))
minus = ket(1, -1) / np.sqrt(2)
rm_ = minus @ minus.conj().T
print("|-><-| =", show(rm_ * 2).tolist(), "/2    1/2|+><+| + 1/2|-><-| =", show(0.5 * rp + 0.5 * rm_).tolist(), " = I/2 (same as the 0/1 coin)")
print("rho(B00) diagonal: P(00), P(01), P(10), P(11) =", np.round(np.diag(rb).real, 2).tolist())
