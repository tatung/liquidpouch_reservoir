# Modeling The States of Liquid Phase Change Pouch Actuators by Reservoir
# Computing (IROS 2025): README script + PhysRes, CPU only.
#
#   docker build -t liquidpouch:demo .
#   docker run --rm liquidpouch:demo
#
# The authors' OptiTrack array (Google Drive link in the README) asks for a
# login, so the default run uses a small synthetic array of the same layout.
# With the real file (estimated 8-10 GB of RAM at full length, not tried):
#   docker run --rm -v <data>:/data:ro -e DATA=/data/<file>.npy \
#     liquidpouch:demo
FROM python:3.10-slim-bookworm

RUN apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates git \
 && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir numpy==1.26.4 matplotlib==3.9.4 pandas==2.2.3 \
      seaborn==0.13.2 scikit-learn==1.6.1 tqdm==4.67.1

# PhysRes, the reservoir model that the README asks to install
ENV PHYSRES_DIR=/opt/PhysRes
RUN git clone https://github.com/KawaharaLab/PhysRes "$PHYSRES_DIR" \
 && git -C "$PHYSRES_DIR" checkout 15018e9 \
 && pip install --no-cache-dir -e "$PHYSRES_DIR"

COPY README.md docker/demo/ /demo/
ENV MPLBACKEND=Agg MPLCONFIGDIR=/tmp/mpl OPENBLAS_NUM_THREADS=2 PYTHONUNBUFFERED=1

RUN useradd --create-home demo
USER demo
WORKDIR /home/demo
CMD ["bash", "/demo/run_demo.bash"]
