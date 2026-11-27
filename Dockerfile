# Optional reproducible GPU build. See docs/GPU_RUN.md before building.
FROM pytorch/pytorch:2.1.2-cuda11.8-cudnn8-devel
ENV DEBIAN_FRONTEND=noninteractive PIP_DISABLE_PIP_VERSION_CHECK=1
RUN apt-get update && apt-get install -y --no-install-recommends git build-essential libgl1 libglib2.0-0 && rm -rf /var/lib/apt/lists/*
WORKDIR /opt/project249
COPY . /opt/project249
RUN python -m pip install --no-cache-dir numpy==1.26.4 scipy==1.11.4 pandas==2.2.3 scikit-learn==1.4.2 matplotlib==3.8.4 PyYAML==6.0.2 Pillow==10.4.0 joblib==1.4.2 setuptools==69.5.1 wheel ninja
RUN python -m pip install --no-cache-dir spconv-cu118==2.3.6 numba==0.59.1 tensorboardX==2.6.2.2 easydict==1.13 scikit-image==0.22.0 tqdm==4.66.5 SharedArray==3.2.4 opencv-python==4.10.0.84 pyquaternion==0.9.9
RUN git clone https://github.com/open-mmlab/OpenPCDet.git external/OpenPCDet && git -C external/OpenPCDet checkout 233f849829b6ac19afb8af8837a0246890908755
ENV TORCH_CUDA_ARCH_LIST="8.6" MAX_JOBS=2
RUN cd external/OpenPCDet && python -m pip install --no-build-isolation -e .
RUN python -m pip install --no-build-isolation --no-deps -e . && python scripts/fetch_sources.py --offline
CMD ["bash"]
