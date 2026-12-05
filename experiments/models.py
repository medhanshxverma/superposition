"""Sequential binary likelihoods. Symbols 0 and 1 denote up and down."""
import numpy as np
from numba import njit
from scipy.optimize import minimize
from scipy.spatial.transform import Rotation
from sklearn.linear_model import LogisticRegression
from time import perf_counter

def instrument(v):
    o,d,g,p,eta=v
    rotation=Rotation.from_rotvec([2*o,0.,d]).as_matrix()
    channel=np.eye(4); channel[1:,1:]=np.diag([(1-g)*np.sqrt(1-p)]*2+[1-p])@rotation
    channel[3,0]=p
    maps=[]
    for sign in (1,-1):
        m=np.diag([1.,np.sqrt(1-eta**2),np.sqrt(1-eta**2),1.])/2
        m[0,3]=m[3,0]=sign*eta/2
        maps.append(m@channel)
    return np.array(maps),np.array([1.,0,0,0]),np.array([1.,0,0,0])

def hidden(v):
    a,b,c,d=v
    transition=np.array([[1-a,b],[a,1-b]])
    emissions=np.array([c,d])
    return np.array([np.diag(e)@transition for e in (emissions,1-emissions)]),np.ones(2),np.array([.5,.5])

@njit(cache=True)
def filtering(symbols,maps,mass,state):
    prediction=np.zeros(len(symbols)); states=np.zeros((len(symbols),len(state))); nll=0.
    for i,j in enumerate(symbols):
        prediction[i]=mass@(maps[0]@state)
        state=maps[j]@state
        prob=mass@state
        if prob<=0: return np.inf,prediction,states
        nll-=np.log(prob)
        state=state/prob
        states[i]=state
    return nll,prediction,states

def latent(y,train,val,factory):
    starts=([(.4,.1,.12,.1,.7),(.85,-.3,.4,.2,.4)] if factory==instrument else [(.1,.15,.8,.2),(.35,.25,.3,.7)])
    bounds=([(0,1.57),(-1,1),(0,1),(0,.999),(.001,.999)] if factory==instrument else [(.001,.999)]*4)
    best=float("inf"); selected=None; runs=[]
    for x in starts:
        start=perf_counter()
        fit=minimize(lambda v: filtering(y[:train],*factory(v))[0]/train,x,method="L-BFGS-B",bounds=bounds,options={"maxiter":100})
        maps,mass,state=factory(fit.x)
        _,pred,_=filtering(y[:val],maps,mass,state)
        score=logloss(pred[train:],y[train:val]).mean()
        runs.append(dict(start=x,parameters=fit.x.tolist(),train_nll=float(fit.fun*train),validation_logloss=score,success=bool(fit.success),message=str(fit.message),evaluations=fit.nfev,seconds=perf_counter()-start))
        if score<best: best=score; selected=fit.x
    return factory(selected),runs

def logloss(p,y):
    with np.errstate(divide="ignore"):
        return -np.log(np.where(y==0,p,1-p))

def context_probs(y,end):
    table=np.ones((4,2))*.5
    for i in range(2,end): table[2*y[i-2]+y[i-1],y[i]]+=1
    by_one=table.reshape(2,2,2).sum(axis=0)-.5
    count=np.bincount(y[:end],minlength=2)
    feats=np.column_stack([y[:end-2],y[1:end-1]])
    contexts=np.array([[0,0],[0,1],[1,0],[1,1]])
    if len(np.unique(y[2:end]))==2:
        logistic=LogisticRegression(C=1.).fit(feats,y[2:end]).predict_proba(contexts)[:,0]
    else: logistic=np.repeat((count[0]+.5)/(end+1),4)
    # Count order-one transitions including the first transition.
    by_one=np.ones((2,2))*.5
    np.add.at(by_one,(y[:end-1],y[1:end]),1)
    return {"Frequency":np.repeat((count[0]+.5)/(end+1),4),"Majority":np.repeat(float(count[0]>=count[1]),4),"Persistence":np.array([1.,0,1,0]),"Markov 1":np.tile(by_one[:,0]/by_one.sum(axis=1),2),"Markov 2":table[:,0]/table.sum(axis=1),"Ridge logistic":logistic}

def context_forecast(p,y,h):
    transition=np.zeros((4,4))
    for c in range(4):
        transition[c,(c%2)*2:(c%2)*2+2]=[p[c],1-p[c]]
    contexts=2*np.r_[0,y[:-1]]+y
    return (np.linalg.matrix_power(transition,h-1)@p)[contexts]

def latent_forecast(y,model,h):
    maps,mass,state=model
    _,_,states=filtering(y,maps,mass,state)
    transition = maps.sum(axis=0)
    row = np.einsum("i,ij->j",mass,maps[0])
    for _ in range(h-1):
        row = np.einsum("i,ij->j",row,transition)
    return np.einsum("ij,j->i",states,row)
