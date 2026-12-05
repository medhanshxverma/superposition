"""Diagnostics complementary to the primary protocol and instrument ablations."""
import json
from pathlib import Path
import numpy as np
from scipy.linalg import expm
from qiskit import QuantumCircuit
from qiskit.quantum_info import DensityMatrix
import qutip as qt
import quantum as q
from .models import filtering,instrument
from .study import synth
from .advanced import qutrit

def main():
    y,_=synth(5); diag=[]
    for eta in [0,.35,1]:
        for g,p in [(0,0),(.35,.1),(1,.1)]:
            maps,mass,_=instrument([.7,.2,g,p,eta])
            for z in (-1,0,1):
                nll,_,states=filtering(y,maps,mass,np.array([1.,0,0,z]))
                diag.append(dict(eta=eta,g=g,p=p,initial_z=z,mean_nll=nll/len(y),final=states[-1].tolist()))
    gate_rows=[]
    for gate in ("x","y","z","h","s","rx","ry","rz"):
        r=q.mixed([.2,-.5,.4]); qc=QuantumCircuit(1)
        if gate.startswith("r"): getattr(qc,gate)(.8,0)
        else: getattr(qc,gate)(0)
        gate_rows.append(dict(gate=gate,input=q.bloch(r).tolist(),angle=.8,expected=q.bloch(DensityMatrix(r).evolve(qc).data).tolist()))
    diffs=[]; h=.51*qt.sigmax()+.22*qt.sigmaz(); initial=qt.Qobj(q.mixed([.3,.2,-.5]))
    r=(-1j*h).expm()*initial*(1j*h).expm()
    r=.8*r+.2*qt.sigmaz()*r*qt.sigmaz()
    k0=qt.Qobj(np.diag([1,np.sqrt(.83)]));k1=np.sqrt(.17)*qt.destroy(2)
    result=k0*r*k0.dag()+k1*r*k1.dag()
    diffs.append(float(np.max(abs(result.full()-q.apply(initial.full(),q.operators(.51,.44,.4,.17))))))
    # Measured matrix likelihood, saturated in p,s. Profile along gamma, hold p,s at MLE.
    data=json.loads(Path("evidence/audit.json").read_text());P=np.array(data["P"])
    counts=np.array([[1610,1346],[1346,1038]])
    profile=[]
    for gamma in np.linspace(0,1,21):
        ops=q.operators(data["fit"]["omega"],0,gamma,data["fit"]["p"])
        Q=np.array([np.diag(q.apply(q.basis(i),ops)).real for i in (0,1)])
        profile.append([gamma,float((counts*np.log(Q)).sum())])
    tri=qutrit([.6,.8,-.3,.2]);assert np.all(tri>=0) and np.allclose(tri.sum(axis=1),1)
    # Stationary state example vs split-step operator composition.
    rates=[.7,.3,.2,.1,.04];L=q.generator(*rates);r=q.continuous(q.basis(0),L,500)
    out=dict(ablations=diag,gateFixtures=gate_rows,qutip_discrete_max=max(diffs),profile=profile,steady_bloch=q.bloch(r).tolist(),steady_residual=float(np.max(abs(L@r.ravel(order="F")))))
    Path("evidence/diagnostics.json").write_text(json.dumps(out,indent=2))
if __name__=="__main__": main()
