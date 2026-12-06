"""Exploratory population fits to all 64 six-symbol words, tested through length 8."""

import argparse
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
from .optimize_v04 import decode, encode
from .classical_v03 import START_VECTORS
from .study_v04 import generator, words, hmm_maps, compare_words
from .validation_v03 import dump


def cross_entropy(x, k, target):
    A, e = decode(x, k)
    nodes = [np.ones((1, k)) / k]
    for _ in range(int(np.log2(len(target)))):
        h = nodes[-1]
        pair = np.stack((h * e, h * (1 - e)), axis=1).reshape(-1, k)
        nodes.append(np.einsum("ij,jk->ik", pair, A))
    p = nodes[-1].sum(axis=1)
    adj = np.broadcast_to((-target / p)[:, None], nodes[-1].shape)
    gA = np.zeros_like(A)
    ge = np.zeros_like(e)
    for h in reversed(nodes[:-1]):
        pair = np.stack((h * e, h * (1 - e)), axis=1).reshape(-1, k)
        gA += np.einsum("ij,ik->jk", pair, adj)
        back = np.einsum("ij,kj->ik", adj, A).reshape(-1, 2, k)
        ge += np.sum(h * (back[:, 0] - back[:, 1]), axis=0)
        adj = back[:, 0] * e + back[:, 1] * (1 - e)
    dA = A * (gA - (A * gA).sum(axis=1, keepdims=True))
    return -np.sum(target * np.log(p)), np.r_[dA[:, :-1].ravel(), ge * e * (1 - e)]


def run(out):
    report = {}
    for gen in ["weak", "strong", "fair", "persistent"]:
        oracle = generator(gen)
        target = words(oracle, 6)[-1]
        report[gen] = {"Oracle": compare_words(oracle, oracle)}
        for k in [2, 3, 4]:
            rows = []
            for start in START_VECTORS["hmm"][str(k)][:2]:
                x = encode(*map(np.array, start))
                opt = minimize(
                    cross_entropy,
                    x,
                    args=(k, target),
                    jac=True,
                    bounds=[(-20, 20)] * len(x),
                    method="L-BFGS-B",
                    options=dict(ftol=1e-15, gtol=1e-10, maxfun=1000, maxiter=1000),
                )
                rows.append(
                    dict(
                        objective=opt.fun,
                        evaluations=opt.nfev,
                        stop=str(opt.message),
                        parameters=opt.x.tolist(),
                        **compare_words(hmm_maps(*decode(opt.x, k)), oracle),
                    )
                )
            report[gen][f"HMM {k}"] = dict(
                selected=int(np.argmin([r["objective"] for r in rows])), runs=rows
            )
    dump(out / "projection.json", report)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("out", type=Path)
    run(p.parse_args().out)
