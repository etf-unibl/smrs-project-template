# SMRS course development environment (Session 3: reproducible environment).
# Pin the base image by digest for full reproducibility, e.g.
#   FROM ubuntu:24.04@sha256:<digest>
FROM ubuntu:24.04

ARG DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential gcc gdb cmake ninja-build make \
        gcc-arm-none-eabi libnewlib-arm-none-eabi gdb-multiarch \
        gcc-riscv64-unknown-elf binutils-riscv64-unknown-elf \
        qemu-system-arm qemu-system-misc \
        cppcheck clang-format clang-tidy \
        gcovr lcov \
        python3 python3-pip python3-venv \
        ruby \
        git ca-certificates curl unzip \
    && rm -rf /var/lib/apt/lists/*

# Ceedling (Session 5 TDD workflow); Unity/CMock come with it.
RUN gem install --no-document ceedling -v '~> 1.0'

# Renode system simulator (Session 2, Lab 2 Task 6) - pinned release, verified by SHA-256,
# with Robot Framework for automated tests (renode-test).
ARG RENODE_VERSION=1.17.0
ARG RENODE_SHA256=4ba7c68b59e2447f188ef4b4b112fcccd2802582c460beedceb63b84e5605a5f
RUN curl -sSL -o /tmp/renode.tgz \
        https://github.com/renode/renode/releases/download/v${RENODE_VERSION}/renode-${RENODE_VERSION}.linux-portable.tar.gz \
    && echo "${RENODE_SHA256}  /tmp/renode.tgz" | sha256sum -c - \
    && mkdir -p /opt/renode && tar xzf /tmp/renode.tgz -C /opt/renode --strip-components=1 && rm /tmp/renode.tgz \
    && python3 -m venv /opt/renode-venv \
    && /opt/renode-venv/bin/pip install --no-cache-dir -q -r /opt/renode/tests/requirements.txt
ENV PATH="/opt/renode:/opt/renode-venv/bin:${PATH}"

# Record tool versions in the image (evidence for reproducibility)
RUN { gcc --version | head -1; arm-none-eabi-gcc --version | head -1; riscv64-unknown-elf-gcc --version | head -1; \
      qemu-system-riscv32 --version | head -1; renode --version | head -1; cmake --version | head -1; \
      cppcheck --version; clang-format --version; gcovr --version | head -1; python3 --version; \
      ceedling version 2>/dev/null | head -3; } > /etc/smrs-toolchain-versions.txt

ENV PYTHONDONTWRITEBYTECODE=1
