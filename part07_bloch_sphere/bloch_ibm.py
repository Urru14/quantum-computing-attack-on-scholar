# Part 7: where does a REAL IBM qubit sit on the Bloch sphere?
# Prepare theta = 60 deg, phi = 45 deg (Ry then Rz), measure in X, Y and Z, 1000 shots each.
# <P> = (n0 - n1) / shots ARE the parts of the Bloch arrow. Exact: (0.612, 0.612, 0.500), length 1.
import numpy as np
from qiskit import QuantumCircuit
from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager
from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2 as Sampler


def tomo(basis):
    qc = QuantumCircuit(1, 1)
    qc.ry(np.pi / 3, 0); qc.rz(np.pi / 4, 0)          # theta 60, phi 45
    if basis == "X":
        qc.h(0)
    elif basis == "Y":
        qc.sdg(0); qc.h(0)
    qc.measure(0, 0)
    return qc


service = QiskitRuntimeService()
backend = service.backend("ibm_fez")
pm = generate_preset_pass_manager(optimization_level=1, backend=backend)
bases = ("X", "Y", "Z")
job = Sampler(mode=backend).run([pm.run(tomo(b)) for b in bases], shots=1000)
print("backend:", backend.name, " job:", job.job_id(), flush=True)
res = job.result()
a = []
for b, r in zip(bases, res):
    c = r.data.c.get_counts()
    n0, n1 = c.get("0", 0), c.get("1", 0)
    a.append((n0 - n1) / 1000)
    print(f"qubit in {b}, 1000 shots: {{'0': {n0}, '1': {n1}}}   <{b}> = {a[-1]:+.3f}")
L = float(np.linalg.norm(a))
print(f"real Bloch arrow = ({a[0]:+.3f}, {a[1]:+.3f}, {a[2]:+.3f})  length {L:.3f}  purity (1+L^2)/2 = {(1 + L * L) / 2:.3f}")
