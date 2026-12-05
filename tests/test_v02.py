import csv,json
from pathlib import Path
import numpy as np
import pytest
from experiments.validation_v02 import datasets,sequential_nll,starts,block_ci
from experiments.models import instrument,hidden,filtering
@pytest.mark.parametrize("source",["GBP","JPY","US-equity"])
@pytest.mark.parametrize("lag",[1,5])
def test_v02_alignment(source,lag):
    dates,y,tr,va=datasets(source,lag)
    assert dates[tr-1]<dates[tr]<dates[va]<dates[-1]
    with open(f"evidence/v02/predictions-{source}-{lag}.csv") as f: rows=list(csv.DictReader(f))
    for row in rows:
        i=np.searchsorted(dates,row["origin"]);j=i+int(row["h"])
        assert i>=va and dates[j]==row["target"] and int(row["symbol"])==y[j]
        assert float(row["Constant 50%"])==.5 and len(row)==13
@pytest.mark.parametrize("name,make",[("HMM",hidden),("Instrument",instrument)])
def test_optimizer_objective(name,make):
    y=np.array([0,0,1,0,1,1,1,0]);assert len(set(starts(name)))==4
    for x in starts(name): assert abs(sequential_nll(y,*make(x))-filtering(y,*make(x))[0])<1e-12
def test_primary_intervals():
    r=block_ci(np.full(80,.125),5);assert r["lo"]==r["hi"]==r["family_lo"]==r["family_hi"]==.125
