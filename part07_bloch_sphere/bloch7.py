"""Part 7 real runs (28 Nov): the Bloch sphere both ways + a tomography of one state (sim, 1000 shots per axis)."""
import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit.quantum_info import Statevector, DensityMatrix
from qiskit_aer import AerSimulator
import qiskit, qiskit_aer
I2 = np.eye(2); X = np.array([[0, 1], [1, 0]]); Y = np.array([[0, -1j], [1j, 0]]); Z = np.diag([1, -1])
th, ph = np.pi / 3, np.pi / 4                                   # 60°, 45°
psi = np.array([np.cos(th / 2), np.exp(1j * ph) * np.sin(th / 2)])
rho = np.outer(psi, psi.conj())
n = np.array([np.sin(th) * np.cos(ph), np.sin(th) * np.sin(ph), np.cos(th)])
rho2 = 0.5 * (I2 + n[0] * X + n[1] * Y + n[2] * Z)
print(f"qiskit {qiskit.__version__} aer {qiskit_aer.__version__}")
print(f"state theta=60 phi=45: psi = [{psi[0].real:.4f}, {psi[1].real:.4f}{psi[1].imag:+.4f}j]")
print(f"n = ({n[0]:.4f}, {n[1]:.4f}, {n[2]:.4f})  |n| = {np.linalg.norm(n):.4f}")
print(f"max |psi><psi| - (I + n.sigma)/2| = {np.abs(rho - rho2).max():.1e}")
print(f"purity Tr(rho^2) = {np.trace(rho @ rho).real:.4f}")
# mixed: 0.9|0><0| + 0.1|1><1| (Part 6) -> a = (0,0,0.8); coin machine 1/2|+><+| + 1/2|-><-| = I/2 -> a = 0
for name, r in (("0.9|0><0|+0.1|1><1|", np.diag([0.9, 0.1])), ("coin machine I/2", I2 / 2)):
    a = [np.trace(r @ s).real for s in (X, Y, Z)]
    print(f"mixed {name}: a = ({a[0]:.2f}, {a[1]:.2f}, {a[2]:.2f})  |a| = {np.linalg.norm(a):.2f}  purity = {np.trace(r @ r).real:.2f}  (1+|a|^2)/2 = {(1 + np.dot(a, a)) / 2:.2f}")
# spin route: +hbar/2 eigenvector of S.n (hbar = 1 units of hbar/2)
Sn = n[0] * X + n[1] * Y + n[2] * Z
w, v = np.linalg.eigh(Sn); vp = v[:, np.argmax(w)]; vp = vp * np.exp(-1j * np.angle(vp[0]))
print(f"S.n eigenvalues (units hbar/2): {w.round(6)}  +eigvec = [{vp[0].real:.4f}, {vp[1].real:.4f}{vp[1].imag:+.4f}j]  |<eig|psi>| = {abs(vp.conj() @ psi):.6f}")
# antipode
psim = np.array([np.sin(th / 2), -np.exp(1j * ph) * np.cos(th / 2)])
print(f"antipode overlap |<psi(+)|psi(-)>| = {abs(psi.conj() @ psim):.1e}")
# global phase
U = np.array([[1, 1], [1, -1]]) / np.sqrt(2); g = np.exp(0.7j)
print(f"global phase: <psi|H|psi> = {psi.conj() @ U @ psi:.4f}, with e^(0.7i): {(g * psi).conj() @ U @ (g * psi):.4f}")
# tomography on the simulator: measure along Z, X, Y, 1000 shots each
sim = AerSimulator(seed_simulator=2026)
res = {}
for ax in "XYZ":
    qc = QuantumCircuit(1, 1); qc.ry(th, 0); qc.rz(ph, 0)
    if ax == "X": qc.h(0)
    if ax == "Y": qc.sdg(0); qc.h(0)
    qc.measure(0, 0)
    c = sim.run(transpile(qc, sim), shots=1000).result().get_counts()
    c = {k: c.get(k, 0) for k in "01"}; res[ax] = (c["0"] - c["1"]) / 1000
    print(f"tomography {ax}: {c}  <{ax}> = {res[ax]:+.3f}")
m = np.array([res["X"], res["Y"], res["Z"]])
print(f"measured Bloch vector = ({m[0]:+.3f}, {m[1]:+.3f}, {m[2]:+.3f})  length {np.linalg.norm(m):.3f}  exact ({n[0]:.3f}, {n[1]:.3f}, {n[2]:.3f})")
