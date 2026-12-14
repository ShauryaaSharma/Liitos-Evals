FROM python:3.13.5-slim
RUN apt-get update && apt-get install -y --no-install-recommends git patch && rm -rf /var/lib/apt/lists/*
WORKDIR /workspace
COPY base/ /workspace/
ENV PYTHONPATH=/workspace
RUN python -m compileall -q /workspace
RUN git init -q && git add . && git -c user.name=Benchmark -c user.email=benchmark@example.invalid commit -qm baseline
