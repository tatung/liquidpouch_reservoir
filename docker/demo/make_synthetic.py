"""Write a SYNTHETIC stand-in for the authors' OptiTrack array (its link asks for a login).

Layout from the README and the paper: experiments x time steps x 16 columns
(5 markers x (x, y, z), then the heater on/off signal). Marker 2 is the
centre one. All amplitudes and time constants are assumptions of this
replication; no number obtained with this file is a result of the paper.
"""
import argparse

import numpy as np

CORNERS = np.array([[-10, 10], [10, 10], [0, 0], [10, -10], [-10, -10]], float)


def experiment(rng, steps):
    """One trial: 5 heating cycles, first-order inflation, 0.05 mm noise."""
    t_on = rng.integers(1, 41)
    t_off = rng.integers(5, 16)
    time = np.linspace(0, 5 * (t_on + t_off), steps)
    heater = (time % (t_on + t_off)) < t_on
    step = time[1] - time[0]
    height = np.zeros(steps)
    peak = rng.uniform(1.0, 4.0)
    for k in range(1, steps):
        target, tau = (peak, 8.0) if heater[k] else (0.0, 4.0)
        height[k] = height[k - 1] + (target - height[k - 1]) * min(step / tau, 1)
    out = np.zeros((steps, 16))
    offset = rng.normal(0, 1.0, 3)
    for m, (x, y) in enumerate(CORNERS):
        gain = 1.0 if m == 2 else 0.15
        out[:, 3 * m] = x * (1 - 0.01 * height) + offset[0]
        out[:, 3 * m + 1] = y * (1 - 0.01 * height) + offset[1]
        out[:, 3 * m + 2] = gain * height + offset[2]
    out[:, :15] += rng.normal(0, 0.05, (steps, 15))
    out[:, 15] = heater
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output")
    parser.add_argument("--steps", type=int, default=1958)
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()
    rng = np.random.default_rng(args.seed)
    data = np.stack([experiment(rng, args.steps) for _ in range(416)])
    np.save(args.output, data)
    print(f"[demo] synthetic array {data.shape} written, seed {args.seed}")


if __name__ == "__main__":
    main()
