# Part 6: half of a Bell pair on a REAL IBM quantum computer.
# Make B00 (H then CNOT), then measure ONLY qubit A (qubit 0) in X, in Y and in Z, 1000 shots each.
# <P> = (n0 - n1) / shots.  For rho_A = I/2 all three averages are 0.
from qiskit import QuantumCircuit
from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager
from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2 as Sampler


def half_pair(basis):
    qc = QuantumCircuit(2, 1)
    qc.h(0); qc.cx(0, 1)                               # the Bell pair B00
    if basis == "X":
        qc.h(0)                                        # measure A in X
    elif basis == "Y":
        qc.sdg(0); qc.h(0)                             # measure A in Y
    qc.measure(0, 0)                                   # qubit B is never measured
    return qc


service = QiskitRuntimeService()
backend = service.backend("ibm_fez")
pm = generate_preset_pass_manager(optimization_level=1, backend=backend)
bases = ("X", "Y", "Z")
job = Sampler(mode=backend).run([pm.run(half_pair(b)) for b in bases], shots=1000)
print("backend:", backend.name, " job:", job.job_id(), flush=True)
res = job.result()
for b, r in zip(bases, res):
    c = r.data.c.get_counts()
    n0, n1 = c.get("0", 0), c.get("1", 0)
    print(f"qubit A in {b}, 1000 shots: {{'0': {n0}, '1': {n1}}}   <{b}> = {(n0 - n1) / 1000:+.3f}")
