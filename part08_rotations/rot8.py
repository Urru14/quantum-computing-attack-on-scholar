"""Part 8 real runs (29 Nov): rotations, notes pp18-20.
A small steps -> finite rotation (axes and spin), Taylor result, X and H from R_n(theta), 2pi = -I, and a tomography of a
qubit turned about a tilted axis (Aer, 1000 shots per axis, seed 2026)."""
import numpy as np
from scipy.linalg import expm
from qiskit import QuantumCircuit, transpile
from qiskit.circuit.library import UnitaryGate, RXGate, RYGate, RZGate
from qiskit_aer import AerSimulator
import qiskit, qiskit_aer

I2 = np.eye(2); X = np.array([[0, 1], [1, 0]]); Y = np.array([[0, -1j], [1j, 0]]); Z = np.diag([1, -1])
print(f"qiskit {qiskit.__version__} aer {qiskit_aer.__version__}")


def R(n, th):                     # notes p20: I cos(th/2) - i (sigma.n) sin(th/2)
    n = np.asarray(n, float) / np.linalg.norm(n)
    sn = n[0] * X + n[1] * Y + n[2] * Z
    return I2 * np.cos(th / 2) - 1j * sn * np.sin(th / 2)


# A: rotation of axes by many small steps (notes p18-19): one step x' = x + y d, y' = y - x d
th = np.pi / 3
exact = np.array([[np.cos(th), np.sin(th)], [-np.sin(th), np.cos(th)]])
print("A  axes, theta = 60 deg: (1 + small step)^n vs exact rotation matrix")
for n in (1, 10, 100, 1000, 10**6):
    d = th / n
    step = np.array([[1, d], [-d, 1]])
    err = np.abs(np.linalg.matrix_power(step, n) - exact).max()
    print(f"   n = {n:>7}: max error {err:.1e}")
# the point (1, 0) seen in the turned axes
p = np.array([1.0, 0.0])
print(f"   point (1,0) in the turned axes: ({(exact @ p)[0]:.4f}, {(exact @ p)[1]:.4f})  = (cos60, -sin60)")

# B: spin, (1 - i sigma_z theta/(2n))^n -> e^{-i sigma_z theta/2}
print("B  spin, theta = 60 deg: (1 - i sz th/2n)^n vs e^(-i sz th/2)")
E = expm(-1j * Z * th / 2)
for n in (1, 10, 100, 1000, 10**6):
    err = np.abs(np.linalg.matrix_power(I2 - 1j * Z * th / (2 * n), n) - E).max()
    print(f"   n = {n:>7}: max error {err:.1e}")
print(f"   e^(-i sz pi/6) = diag({E[0,0]:.4f}, {E[1,1]:.4f})")

# C: Taylor result for random axes and angles
rng = np.random.default_rng(2026)
worst = 0
for _ in range(1000):
    n = rng.normal(size=3); n /= np.linalg.norm(n); t = rng.uniform(0, 4 * np.pi)
    sn = n[0] * X + n[1] * Y + n[2] * Z
    worst = max(worst, np.abs(expm(-1j * sn * t / 2) - R(n, t)).max())
print(f"C  e^(-i s.n th/2) vs I cos - i s.n sin, 1000 random axes/angles: max diff {worst:.1e}")
print(f"   (sigma.n)^2 = I for n=(1,2,2)/3: max diff {np.abs(np.linalg.matrix_power((X + 2 * Y + 2 * Z) / 3, 2) - I2).max():.1e}")

# D: the notes' example, X = i R_x(pi)
Rx = R([1, 0, 0], np.pi)
print(f"D  R_x(pi) = {np.round(Rx, 6).tolist()}  (= -iX)")
print(f"   i R_x(pi) = {np.round(1j * Rx, 6).real.tolist()}  max diff from X {np.abs(1j * Rx - X).max():.1e}")
print(f"   qiskit RXGate(pi) vs formula: max diff {np.abs(RXGate(np.pi).to_matrix() - Rx).max():.1e}"
      f"   RY(1.0): {np.abs(RYGate(1.0).to_matrix() - R([0, 1, 0], 1.0)).max():.1e}"
      f"   RZ(1.0): {np.abs(RZGate(1.0).to_matrix() - R([0, 0, 1], 1.0)).max():.1e}")
# Y, Z the same way; H about the tilted axis (x+z)/sqrt2
for name, ax, M in (("Y", [0, 1, 0], Y), ("Z", [0, 0, 1], Z), ("H", [1, 0, 1], (X + Z) / np.sqrt(2))):
    print(f"   {name} = i R_n(pi), n = {ax}: max diff {np.abs(1j * R(ax, np.pi) - M).max():.1e}")

# E: a full turn
print(f"E  R_z(2pi) = {np.round(R([0,0,1], 2*np.pi), 6).real.tolist()} (= -I)   R_z(4pi) = {np.round(R([0,0,1], 4*np.pi), 6).real.tolist()}")
psi = np.array([0.6, 0.8])
print(f"   on psi = 0.6|0>+0.8|1>: R(2pi)psi = {np.round(R([0,0,1], 2*np.pi) @ psi, 4).real.tolist()}, "
      f"probabilities {np.round(np.abs(R([0,0,1], 2*np.pi) @ psi)**2, 4).tolist()} (unchanged)")


# F: the arrow turns like a real 3D arrow (Rodrigues) - exact and on the simulator
def bloch(v):
    return np.array([np.real(v.conj() @ S @ v) for S in (X, Y, Z)])


def rodrigues(v, k, t):
    k = np.asarray(k, float) / np.linalg.norm(k)
    return v * np.cos(t) + np.cross(k, v) * np.sin(t) + k * (k @ v) * (1 - np.cos(t))


sim = AerSimulator(seed_simulator=2026)
k = [1, 0, 1]
for deg in (90, 180):
    t = np.radians(deg)
    U = R(k, t)
    v_ex = bloch(U @ np.array([1, 0]))
    v_rod = rodrigues(np.array([0, 0, 1.0]), k, t)
    out = []
    for ax in "XYZ":
        qc = QuantumCircuit(1, 1); qc.append(UnitaryGate(U), [0])
        if ax == "X": qc.h(0)
        if ax == "Y": qc.sdg(0); qc.h(0)
        qc.measure(0, 0)
        c = sim.run(transpile(qc, sim), shots=1000).result().get_counts()
        n0, n1 = c.get("0", 0), c.get("1", 0)
        out.append((ax, n0, n1, (n0 - n1) / 1000))
    print(f"F  turn |0> by {deg} deg about (x+z)/sqrt2: arrow exact ({v_ex[0]:+.4f}, {v_ex[1]:+.4f}, {v_ex[2]:+.4f}), "
          f"3D-rotation formula ({v_rod[0]:+.4f}, {v_rod[1]:+.4f}, {v_rod[2]:+.4f})")
    print("   sim 1000 shots: " + ",  ".join(f"{a}: {p0}/{p1} -> {e:+.3f}" for a, p0, p1, e in out))
