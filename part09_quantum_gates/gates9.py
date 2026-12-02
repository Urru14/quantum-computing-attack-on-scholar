"""Part 9 real runs (30 Nov): single-qubit gates, notes pp21-26.
A unitarity + determinants · B Pauli/H actions, H^2 = I, the real sqrt(NOT) · C H on n qubits = random number (Aer)
D Rx Ry Rz, phase gate, S T and their daggers vs Qiskit · E global phase is invisible · F X is not a universal NOT."""
import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit.circuit.library import RXGate, RYGate, RZGate, PhaseGate, SGate, TGate, SdgGate, TdgGate, SXGate, HGate
from qiskit.quantum_info import Statevector
from qiskit_aer import AerSimulator
import qiskit, qiskit_aer

print(f"qiskit {qiskit.__version__} aer {qiskit_aer.__version__}")
I2 = np.eye(2); X = np.array([[0, 1], [1, 0]]); Y = np.array([[0, -1j], [1j, 0]]); Z = np.diag([1, -1])
H = (X + Z) / np.sqrt(2); S = np.diag([1, 1j]); T = np.diag([1, np.exp(1j * np.pi / 4)])
f = lambda z: f"{z.real:+.4f}{z.imag:+.4f}j"

print("A  U U^dagger = I and det U")
for n, U in (("X", X), ("Y", Y), ("Z", Z), ("H", H), ("S", S), ("T", T)):
    print(f"   {n}: max|UU+ - I| = {np.abs(U @ U.conj().T - I2).max():.1e}   det = {f(np.linalg.det(U))}   |det| = {abs(np.linalg.det(U)):.4f}")

print("B  actions")
k0, k1 = np.array([1, 0]), np.array([0, 1])
for n, U in (("X", X), ("Y", Y), ("Z", Z), ("H", H)):
    print(f"   {n}|0> = [{f(U @ k0 @ [1,0])}, {f(U @ k0 @ [0,1])}]   {n}|1> = [{f((U @ k1)[0])}, {f((U @ k1)[1])}]")
print(f"   H^2 = I: max diff {np.abs(H @ H - I2).max():.1e}   (H^2 - X max {np.abs(H @ H - X).max():.1f}, so H is not sqrt(NOT))")
SX = 0.5 * np.array([[1 + 1j, 1 - 1j], [1 - 1j, 1 + 1j]])
print(f"   real sqrt(NOT) = 1/2[[1+i,1-i],[1-i,1+i]]: (SX)^2 = X max diff {np.abs(SX @ SX - X).max():.1e}; qiskit SXGate same: {np.abs(SXGate().to_matrix() - SX).max():.1e}")

print("C  H on every qubit: equal superposition = random number 0..2^n-1")
sv = Statevector.from_label("00").evolve(QuantumCircuit(2).compose(QuantumCircuit(2)))
qc2 = QuantumCircuit(2); qc2.h([0, 1])
print("   H(x)H|00> amplitudes:", np.round(Statevector(qc2).data.real, 4).tolist())
sim = AerSimulator(seed_simulator=2026)
qc = QuantumCircuit(3, 3); qc.h(range(3)); qc.measure(range(3), range(3))
c = sim.run(transpile(qc, sim), shots=8000).result().get_counts()
cnt = [c.get(format(j, "03b"), 0) for j in range(8)]
chi2 = sum((x - 1000) ** 2 / 1000 for x in cnt)
print(f"   3 qubits, 8000 shots, counts for 0..7: {cnt}   chi^2 = {chi2:.2f} (7 dof, 95% limit 14.07)")
mem = sim.run(transpile(qc, sim), shots=12, memory=True).result().get_memory()
print("   first 12 random numbers:", [int(m, 2) for m in mem])

print("D  rotations and phase gates")
th = 1.0
for n, G, A in (("Rx", RXGate, X), ("Ry", RYGate, Y), ("Rz", RZGate, Z)):
    M = I2 * np.cos(th / 2) - 1j * A * np.sin(th / 2)
    print(f"   {n}(1.0): formula vs qiskit max diff {np.abs(G(th).to_matrix() - M).max():.1e}")
Rz = lambda p: np.diag([np.exp(-1j * p / 2), np.exp(1j * p / 2)])
P = lambda p: np.diag([1, np.exp(1j * p)])
print(f"   e^(i phi/2) Rz(phi) = diag(1, e^(i phi)), phi=1.0: max diff {np.abs(np.exp(0.5j) * Rz(1.0) - P(1.0)).max():.1e}")
print(f"   phi=2pi: Rz = {np.round(Rz(2*np.pi),6).real.tolist()}   P = {np.round(P(2*np.pi),6).real.tolist()}")
print(f"   S = P(pi/2) diff {np.abs(SGate().to_matrix() - P(np.pi/2)).max():.1e}   T = P(pi/4) diff {np.abs(TGate().to_matrix() - P(np.pi/4)).max():.1e}")
print(f"   T^2 = S diff {np.abs(T @ T - S).max():.1e}   S^2 = Z diff {np.abs(S @ S - Z).max():.1e}   T^8 = I diff {np.abs(np.linalg.matrix_power(T, 8) - I2).max():.1e}")
print(f"   S+ = diag(1, {f(SdgGate().to_matrix()[1,1])})   T+ = diag(1, {f(TdgGate().to_matrix()[1,1])})   (e^(-i pi/4) = {f(np.exp(-1j*np.pi/4))})")
print(f"   S S+ = I diff {np.abs(S @ SdgGate().to_matrix() - I2).max():.1e}   T T+ = I diff {np.abs(T @ TdgGate().to_matrix() - I2).max():.1e}")


def bloch(v):
    return np.array([np.real(np.conj(v) @ A @ v) for A in (X, Y, Z)])


print("E  global phase: Rz(phi) and P(phi) on |+>, phi = 1.0")
plus = np.array([1, 1]) / np.sqrt(2)
print(f"   Bloch arrow Rz: {np.round(bloch(Rz(1.0) @ plus), 4).tolist()}   P: {np.round(bloch(P(1.0) @ plus), 4).tolist()}")

print("F  X is not a universal NOT")
t, p = np.radians(60), np.radians(45)
psi = np.array([np.cos(t / 2), np.exp(1j * p) * np.sin(t / 2)])
opp = np.array([np.sin(t / 2), -np.exp(1j * p) * np.cos(t / 2)])
print(f"   psi (60,45) arrow {np.round(bloch(psi), 4).tolist()}   X psi {np.round(bloch(X @ psi), 4).tolist()}   opposite {np.round(bloch(opp), 4).tolist()}")
print(f"   |<opp|X psi>|^2 = {abs(np.vdot(opp, X @ psi))**2:.4f} (1 would mean X psi is the opposite)   |<opp|psi>|^2 = {abs(np.vdot(opp, psi))**2:.1e}")
print(f"   X|+> = |+>: arrow {np.round(bloch(X @ plus), 4).tolist()} (the opposite of |+> is |->: [-1, 0, 0])")
out = []
for ax in "XYZ":
    q = QuantumCircuit(1, 1); q.ry(t, 0); q.rz(p, 0); q.x(0)
    if ax == "X": q.h(0)
    if ax == "Y": q.sdg(0); q.h(0)
    q.measure(0, 0)
    cc = sim.run(transpile(q, sim), shots=1000).result().get_counts()
    n0, n1 = cc.get("0", 0), cc.get("1", 0); out.append(f"{ax}: {n0}/{n1} -> {(n0-n1)/1000:+.3f}")
print("   sim, X after the (60,45) state, 1000 shots: " + ",  ".join(out))
