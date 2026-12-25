#!/usr/bin/env bash
# 1) PhysRes NARMA10 example (unmodified), 2) README script of this repository.
# DATA=<file.npy>  use the authors' array instead of the synthetic one
# STEPS, SEED      size and seed of the synthetic array
set -uo pipefail
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
result=PASS

echo "[demo] 1/2 PhysRes examples/NARMA10.py"
if (cd "$PHYSRES_DIR/examples" && python NARMA10.py) >"$work/narma.log" 2>"$work/narma.err"; then
  tr '\r' '\n' <"$work/narma.log" | grep -v '^Completed' | grep .
  first="$(grep -oP 'points: \K[0-9.e-]+' "$work/narma.log")"
  second="$(tail -n 1 "$work/narma.log")"
  echo "[demo] NARMA10 test NRMSE: $first and $second (PhysRes README: < 0.1)"
  awk -v a="$first" -v b="$second" 'BEGIN{exit !(a > 0 && a < 0.1 && b > 0 && b < 0.1)}' || result=FAIL
else
  tail -n 5 "$work/narma.err"
  result=FAIL
fi

echo "[demo] 2/2 README script of liquidpouch_reservoir"
data="${DATA:-}"
if [ -z "$data" ]; then
  data="$work/synthetic.npy"
  echo "[demo] The data link of the README asks for a login: SYNTHETIC data, not a result of the paper"
  python /demo/make_synthetic.py "$data" --steps "${STEPS:-1958}" --seed "${SEED:-0}" || result=FAIL
fi
python /demo/run_readme.py /demo/README.md "$data" 2>"$work/readme.err" || { tail -n 8 "$work/readme.err"; result=FAIL; }

echo "[demo] RESULT: $result (software only; the paper's numbers need the authors' data)"
[ "$result" = PASS ]
