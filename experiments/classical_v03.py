"""Smoothed binary context models and scaled Baum–Welch with fixed initial mass."""

import json
from pathlib import Path
import numpy as np

START_VECTORS = json.loads(
    Path(__file__).with_name("initializations_v03.json").read_text()
)
from numba import njit


@njit(cache=True)
def pass_hmm(y, A, e, backward):
    k = len(e)
    prior = np.full(k, 1.0 / k)
    post = np.empty((len(y), k))
    norm = np.empty(len(y))
    pred = np.empty(len(y))
    nll = 0.0
    for t, s in enumerate(y):
        pred[t] = 0.0
        z = 0.0
        for i in range(k):
            pred[t] += prior[i] * e[i]
            post[t, i] = prior[i] * (e[i] if s == 0 else 1 - e[i])
            z += post[t, i]
        norm[t] = z
        nll -= np.log(z)
        for i in range(k):
            post[t, i] /= z
        for i in range(k):
            q = 0.0
            for j in range(k):
                q += post[t, j] * A[j, i]
            prior[i] = q
    trans = np.zeros((k, k))
    em = np.zeros((k, 2))
    if backward:
        b = np.ones(k)
        prev = np.empty(k)
        for t in range(len(y) - 1, -1, -1):
            s = y[t]
            for i in range(k):
                em[i, s] += post[t, i] * b[i]
            if t > 0:
                for j in range(k):
                    b[j] *= (e[j] if s == 0 else 1 - e[j]) / norm[t]
                for i in range(k):
                    q = 0.0
                    for j in range(k):
                        v = A[i, j] * b[j]
                        q += v
                        trans[i, j] += post[t - 1, i] * v
                    prev[i] = q
                b, prev = prev, b
    return pred, nll, trans, em


@njit(cache=True)
def fit_hmm(y, A, e, cap=120):
    last = np.inf
    for t in range(cap + 1):
        _, nll, trans, em = pass_hmm(y, A, e, True)
        cost = (
            nll - 0.01 * (np.log(A).sum() + np.log(e).sum() + np.log(1 - e).sum())
        ) / len(y)
        if abs(last - cost) < 1e-8 or t == cap:
            break
        last = cost
        for i in range(len(e)):
            A[i] = (trans[i] + 0.01) / (trans[i].sum() + len(e) * 0.01)
            e[i] = (em[i, 0] + 0.01) / (em[i].sum() + 0.02)
    grad = 0.0
    for i in range(len(e)):
        counts = trans[i] + 0.01
        grad = max(
            grad,
            np.max(np.abs(counts - counts.sum() * A[i])),
            abs(em[i, 0] + 0.01 - (em[i].sum() + 0.02) * e[i]),
        )
    return A, e, t, abs(last - cost) < 1e-8, nll, grad / len(y)


def hmm_candidates(y, tr, k, cap=120):
    for i in range(4):
        A, e = map(np.array, START_VECTORS["hmm"][str(k)][i])
        initial = [A.tolist(), e.tolist()]
        A, e, t, ok, nll, grad = fit_hmm(y[:tr], A, e, cap)
        pred = pass_hmm(y, A, e, False)[0]
        yield pred, dict(
            start=initial,
            parameters=[A.tolist(), e.tolist()],
            iterations=t,
            evaluations=t + 1,
            converged=bool(ok),
            train=nll / tr,
            gradient_norm=grad,
        )


def markov(y, tr, order, alpha):
    size = 2**order
    context = 0
    rows = np.zeros((size, 2))
    contexts = np.zeros(len(y), dtype=int)
    for i, s in enumerate(y):
        contexts[i] = context
        if order <= i < tr:
            rows[context, s] += 1
        context = (2 * context + int(s)) % size
    return ((rows[:, 0] + alpha) / (rows.sum(axis=1) + 2 * alpha))[contexts]
