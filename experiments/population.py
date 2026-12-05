"""Binary instrument in (rho_BB, rho_DD, Re rho_BD, Im rho_BD) coordinates."""

import numpy as np
from numba import njit


def outcome_maps(parameters):
    """Real-analytic Kraus expansion. Complex inputs differentiate the real formula."""
    o, d, g, p, eta = parameters
    k2 = o * o + d * d / 4
    if abs(k2) < 1e-10:
        c = 1 - k2 / 2 + k2 * k2 / 24
        sinc = 1 - k2 / 6 + k2 * k2 / 120
    else:
        k = np.sqrt(k2)
        c = np.cos(k)
        sinc = np.sin(k) / k
    x, z = o * sinc, d * sinc / 2
    stay = c * c + z * z
    flip = x * x
    zx, cx, cz = z * x, c * x, c * z
    rotation = np.array(
        [
            [stay, flip, 2 * zx, -2 * cx],
            [flip, stay, -2 * zx, 2 * cx],
            [zx, -zx, c * c - z * z + flip, 2 * cz],
            [cx, -cx, -2 * cz, c * c - z * z - flip],
        ]
    )
    channel = rotation.copy()
    channel[0] += p * rotation[1]
    channel[1] *= 1 - p
    channel[2:] *= (1 - g) * np.sqrt(1 - p)
    hi, lo = (1 + eta) / 2, (1 - eta) / 2
    trans = np.sqrt(hi * lo)
    weights = np.array([[hi, lo, trans, trans], [lo, hi, trans, trans]])
    return weights[:, :, None] * channel


def instrument(parameters):
    return (
        outcome_maps(parameters),
        np.array([1.0, 1.0, 0.0, 0.0]),
        np.array([0.5, 0.5, 0.0, 0.0]),
    )


@njit(cache=True)
def forward_backward(y, maps):
    """Scaled forward log likelihood and its derivative with respect to both maps."""
    states = np.empty((len(y) + 1, 4))
    states[0] = np.array([0.5, 0.5, 0.0, 0.0])
    weights = np.empty(len(y))
    nll = 0.0
    grad = np.zeros((2, 4, 4))
    for t, j in enumerate(y):
        for a in range(4):
            value = 0.0
            for b in range(4):
                value += maps[j, a, b] * states[t, b]
            states[t + 1, a] = value
        weight = states[t + 1, 0] + states[t + 1, 1]
        if weight <= 0 or not np.isfinite(weight):
            return np.inf, np.full((2, 4, 4), np.nan)
        weights[t] = weight
        for a in range(4):
            states[t + 1, a] /= weight
        nll -= np.log(weight)
    adj = np.array([1.0, 1.0, 0.0, 0.0])
    prior = np.empty(4)
    for t in range(len(y) - 1, -1, -1):
        j = y[t]
        for a in range(4):
            adj[a] /= weights[t]
        for b in range(4):
            prior[b] = 0.0
            for a in range(4):
                grad[j, a, b] -= adj[a] * states[t, b]
                prior[b] += maps[j, a, b] * adj[a]
        adj, prior = prior, adj
    return nll, grad


def objective(y, v):
    """Reverse derivative through time, complex-step derivative of five small maps."""
    if v[3] == 1 or abs(v[4]) == 1:
        raise ValueError("Square-root endpoint: use the value-only likelihood")
    maps = outcome_maps(v)
    value, map_gradient = forward_backward(y, maps)
    deriv = np.empty(5)
    for j in range(5):
        perturbed = np.array(v, dtype=complex)
        perturbed[j] += 1e-24j
        dm = outcome_maps(perturbed).imag / 1e-24
        deriv[j] = np.sum(map_gradient * dm)
    return value / len(y), deriv / len(y)
