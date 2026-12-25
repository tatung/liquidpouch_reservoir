---
venue: IROS
year: 2025
repo: tatung__liquidpouch_reservoir
url: https://github.com/tatung/liquidpouch_reservoir
commit: 2ef79da
paper: Modeling The States of Liquid Phase Change Pouch Actuators by Reservoir Computing
languages: Python (in the README), C++ (Arduino firmware)
ros: none
upstream_docker: none
replication_files: Dockerfile, docker/demo/
base_image: python:3.10-slim-bookworm
gpu_required: "no"
data: "synthetic (the authors' OptiTrack array on Google Drive asks for a login)"
demo: PhysRes NARMA10 example unmodified, then the README script verbatim on a synthetic array of the documented layout
run_command: docker build -t liquidpouch:demo . && docker run --rm liquidpouch:demo
result: partial
result_detail: "The link to the authors' data asks for a login, so the paper's NRMSE (mean 0.00413, median 0.000159) could not be tested; PhysRes NARMA10 example gives test NRMSE 0.071 and 0.062 (its README: < 0.1); the README script runs unchanged on synthetic data (279 train, 120 test)"
fixes: pinned Python packages; PhysRes pinned to a commit; synthetic array in place of the authors' data
image_size: 669 MB
build_minutes: 2
work_minutes: 12
date: "2026-12-24"
---

## Summary

The README of this repository holds the whole experiment as a Python script, and the reservoir model PhysRes is a separate public repository (KawaharaLab/PhysRes). The motion-capture array that the script loads is a Google Drive file that asks for a login. The paper's numbers could therefore not be tested.

What ran: the NARMA10 example of PhysRes, which meets the claim of its README, and the README script of this repository, verbatim, on **synthetic** data made for this replication. The second part shows only that the published code is complete and works with the documented array layout.

## Repository

- `README.md`: the script (load, prune 17 experiments, shuffle, run the reservoir, fit the readout, compute the errors).
- `thermal_camera/THERMAL_MLX90640/`: Arduino firmware for an M5StickC with an MLX90640 thermal camera.
- Branches `dev` and `serial_log_separate_file`: firmware for the heating cycles (`pouch_heater/`) and a serial logger (`log_serial/`). No branch has motion-capture data. The history has one thermal-camera log (`log_serial/serial_log.txt`, commit 1c4e0ad and nearby, later removed), which holds temperatures, not marker positions.
- No releases and no issues.

## Steps

1. **Search for the data.** The Drive link of the README redirects to the Google sign-in page. We found no other public copy. No login was used and no access was requested.
2. **Paper.** Read from the PDF on a co-author's page. Targets: mean NRMSE 0.00413, median 0.000159, median volume error 0.016 %, on 120 test experiments.
3. **Criterion, written before the first run:** (a) both test errors of the unmodified NARMA10 example under 0.1; (b) the README script runs to the end on an array of 416 experiments x T x 16, with 279 training and 120 test experiments and finite errors, with no threshold on the error. It was not changed. The best possible result was set to partial from the start.
4. **Image.** Python 3.10 with pinned packages and PhysRes at commit 15018e9. It built at the first attempt; no code had to be repaired.
5. **Synthetic data** (`docker/demo/make_synthetic.py`): five markers, five heating cycles per experiment with heating of 1-40 s and cooling of 5-15 s as in the paper, first-order inflation, noise of 0.05 mm. Amplitudes, time constants, offsets and noise are assumptions. T is 1958, not 19588, because the full length needs an estimated 8-10 GB of RAM and adds nothing with invented data. The README itself suggests a downsampling of 10.
6. **Runs.** Three: seed 0 twice (same numbers) and seed 1.

## Result

| Quantity | Reference | This replication |
| --- | --- | --- |
| NARMA10, test NRMSE | < 0.1 (PhysRes README) | 0.0708; 0.0616 with separate training and test calls |
| Pouch states, NRMSE mean / median | 0.00413 / 0.000159 (paper) | **not tested**, the data link asks for a login |
| Volume error, median | 0.016 % (paper) | **not tested**, the data link asks for a login |

Output of the default run (seed 0):

```
[demo] 1/2 PhysRes examples/NARMA10.py
NRMSE after first 100 points: 0.0707936788793818
0.0542568770444348
0.06159598288557608
[demo] NARMA10 test NRMSE: 0.0707936788793818 and 0.06159598288557608 (PhysRes README: < 0.1)
[demo] 2/2 README script of liquidpouch_reservoir
[demo] The data link of the README asks for a login: SYNTHETIC data, not a result of the paper
[demo] synthetic array (416, 1958, 16) written, seed 0
[demo] README code output (mean, std, median NRMSE):
0.08699657297420503
0.14732743920396016
0.015477872866325897
[demo] train 279, test 120, arrays (120, 1958, 15)
[demo] PhysRes       README metric: mean 0.08700 median 0.01548 | RMSE 0.0667 mm
[demo] training mean README metric: mean 0.92775 median 0.26513 | RMSE 1.0099 mm
[demo] README script: OK
[demo] RESULT: PASS (software only; the paper's numbers need the authors' data)
```

With seed 1 the README metric is 0.0832 (mean) and 0.0156 (median). These values describe the invented data and must not be compared with the paper.

### A question about the array layout

We do not know how the authors' array is stored, so this is a question and not a finding about the paper.

The paper describes the input as "shifted ahead in time by 9,794 steps", half of the T = 19,588 time steps. The README script flattens each experiment to one row and shifts that row by T/2. With the layout of the README (experiments, time, coordinates), a small example with T = 4 and three coordinates gives:

```
input   x0 x1 x2 x3 y0 y1 y2 y3 z0 z1
target  x2 x3 y0 y1 y2 y3 z0 z1 z2 z3
```

- Some shifted pairs are T/2 steps later in the same coordinate (x0 and x2); with 15 coordinates these are 15 of the 29 halves in the target. The others go from one coordinate to the next (x2 and y0). The README says this openly: the shift "may also represent a coordinate shift", and the re-ordered matrix is what it defines as the state of the system. Under that definition the script does what the README describes.
- Some target values, such as y0, are then also in the input row of the same experiment. With 15 coordinates these are 28 of the 29 halves in the target.
- We tried all six axis orders and both flattening orders on a small array of known content. In none of them is every pair a step of T/2 within one coordinate.
- A forecast inside each coordinate would use `Y_[:, :steps_ahead]` as input and `Y_[:, steps_ahead:]` as target, each flattened afterwards. Fig. 4 of the paper shows the second half of every coordinate, which fits both versions.
- In the script, one column of the reshaped output holds the second half of one coordinate and the first half of the next, so the variance in the NRMSE includes the distance between the two. With a shift inside each coordinate this does not happen.

On the synthetic data both versions run and have a similar error (RMSE 0.065 and 0.067 mm for seed 0, with another random input matrix than in the demo). This says nothing about the real data.

## How to reproduce

```
git clone -b osrr-replication https://github.com/OpenSourceRoboticsRepos/tatung__liquidpouch_reservoir.git
cd tatung__liquidpouch_reservoir
docker build -t liquidpouch:demo .
docker run --rm liquidpouch:demo
```

With the authors' file, if you have access to it (not tried with the real file):

```
docker run --rm -v <data>:/data:ro -e DATA=/data/<file>.npy liquidpouch:demo
```

## Limitations / notes

- No result of the paper was reproduced or refuted.
- The firmware was read but not compiled or run: it needs the authors' M5StickC, camera and heater, and it is not part of the reservoir model.
- The MNIST example of PhysRes was not run. It belongs to another paper, and with 60,000 x 10,000 states its pseudo-inverse needs far more than the 6 GB limit used here.
- The volume error of the paper has no code in the README.
- The gripper demonstration needs the hardware.
- If the Drive file becomes public, the paper's numbers can be tested with the same image.

## Reviewer note (2026-12-24)

- Repeated from a fresh clone: the image builds in about one minute and the default run takes about 13 s. The printed errors agree with the first run to at least eight decimals, with seed 0 and with seed 1 (to the digits noted).
- `-e DATA=<file>` was tested with a synthetic file saved outside the container. It gives the same numbers as the default run.
- The demo output is shorter than in the first version: two lines about the overlap of input and target became the question above. The README script itself is still run verbatim.
- The Drive link was opened once more without a login: it still redirects to the Google sign-in page.
