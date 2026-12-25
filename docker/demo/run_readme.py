"""Run the Python code of the README, verbatim, on a given .npy file.

The indented code blocks are extracted from README.md, joined and run with
runpy; only the variable `data_out_interp` (the path of the data) is supplied.
Then the arrays left by that code are checked and compared with a baseline.
"""
import argparse
import os
import re
import runpy
import tempfile

import numpy as np


def readme_code(path):
    """Return the indented blocks of the README as one script."""
    with open(path, encoding="utf-8") as handle:
        lines = handle.read().splitlines()
    return "\n".join(x[4:] for x in lines if re.match(r" {4}", x)) + "\n"


def nrmse(target, pred):
    return float(np.sqrt(np.mean((target - pred) ** 2) / np.var(target)))


def table(target, pred):
    """README metric: one value per test experiment and column."""
    err = [[nrmse(t[:, c], p[:, c]) for c in range(t.shape[1])]
           for t, p in zip(target, pred)]
    return np.array(err)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("readme")
    parser.add_argument("data")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        script = os.path.join(tmp, "readme_script.py")
        with open(script, "w", encoding="utf-8") as handle:
            handle.write(readme_code(args.readme))
        print("[demo] README code output (mean, std, median NRMSE):")
        env = runpy.run_path(script, {"data_out_interp": args.data})

    flat, ahead, split = env["Y"], env["steps_ahead"], env["split"]
    steps, coords = env["total_frames"], env["M"]
    target, pred = env["Y_test_"], env["Ypred_"]
    print(f"[demo] train {split}, test {len(target)}, arrays {target.shape}")

    n = flat.shape[1]
    mean = np.zeros((1, n))
    mean[0, :n - ahead] = flat[:split, ahead:].mean(axis=0)
    mean = np.repeat(mean, len(target), axis=0)
    mean = mean.reshape(len(target), steps, coords, order="F")
    for name, guess in (("PhysRes", pred), ("training mean", mean)):
        err = table(target, guess)
        rows = env["Y_test"] - guess.reshape(len(target), -1, order="F")[:, :n - ahead]
        print(f"[demo] {name:13s} README metric: mean {err.mean():.5f} "
              f"median {np.median(err):.5f} | RMSE {np.sqrt(np.mean(rows ** 2)):.4f} mm")
    good = (split, len(target)) == (279, 120) and target.shape[2] == 15
    good = good and bool(np.isfinite(env["errors"]).all())
    print(f"[demo] README script: {'OK' if good else 'BAD'}")
    raise SystemExit(0 if good else 1)


if __name__ == "__main__":
    main()
