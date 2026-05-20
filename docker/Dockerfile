ARG MOSDEPTH_VERSION=0.3.14
ARG MOSDEPTH_TAG=v0.3.14
ARG MOSDEPTH_SHA256=c5182b74a8f1b66710efa16e122cbc8a197834874b103e7c5c0bd9a6265ae7b6
ARG MOSDEPTH_D4_SHA256=d94d545aef6490ea91f348bcebb2ed74b3e2d1c635abc10d8a65dc8387606160
ARG MOSDEPTH_SOURCE_SHA256=abac67de4547dc5642efd46846044d6b3536d2ca3443b4ca172446edf82eeb42

FROM debian:12-slim AS fetch

ARG MOSDEPTH_VERSION
ARG MOSDEPTH_TAG
ARG MOSDEPTH_SHA256
ARG MOSDEPTH_D4_SHA256
ARG MOSDEPTH_SOURCE_SHA256

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      ca-certificates \
      curl \
      file \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /tmp/build

RUN set -eux; \
    curl -fsSL -o mosdepth \
      "https://github.com/brentp/mosdepth/releases/download/${MOSDEPTH_TAG}/mosdepth"; \
    echo "${MOSDEPTH_SHA256}  mosdepth" | sha256sum -c -; \
    curl -fsSL -o mosdepth_d4 \
      "https://github.com/brentp/mosdepth/releases/download/${MOSDEPTH_TAG}/mosdepth_d4"; \
    echo "${MOSDEPTH_D4_SHA256}  mosdepth_d4" | sha256sum -c -; \
    curl -fsSL -o mosdepth.tar.gz \
      "https://github.com/brentp/mosdepth/archive/refs/tags/${MOSDEPTH_TAG}.tar.gz"; \
    echo "${MOSDEPTH_SOURCE_SHA256}  mosdepth.tar.gz" | sha256sum -c -; \
    chmod 0755 mosdepth mosdepth_d4; \
    file mosdepth | grep -F "x86-64" >/dev/null; \
    file mosdepth | grep -F "statically linked" >/dev/null; \
    file mosdepth_d4 | grep -F "x86-64" >/dev/null; \
    file mosdepth_d4 | grep -F "statically linked" >/dev/null; \
    mkdir -p /opt/mosdepth/bin /opt/mosdepth/share/doc/mosdepth /opt/mosdepth/share/licenses/mosdepth /tmp/source; \
    install -m 0755 mosdepth /opt/mosdepth/bin/mosdepth; \
    install -m 0755 mosdepth_d4 /opt/mosdepth/bin/mosdepth_d4; \
    tar -xzf mosdepth.tar.gz -C /tmp/source --strip-components=1; \
    install -m 0644 /tmp/source/LICENSE /opt/mosdepth/share/licenses/mosdepth/LICENSE; \
    install -m 0644 /tmp/source/README.md /tmp/source/CHANGES.md /opt/mosdepth/share/doc/mosdepth/; \
    cp -a /tmp/source/tests /opt/mosdepth/share/testdata; \
    /opt/mosdepth/bin/mosdepth --version | grep -Fx "mosdepth ${MOSDEPTH_VERSION}" >/dev/null; \
    /opt/mosdepth/bin/mosdepth --help 2>&1 | grep -F "Usage: mosdepth [options]" >/dev/null; \
    /opt/mosdepth/bin/mosdepth_d4 --help 2>&1 | grep -F -- "--d4" >/dev/null

FROM debian:12-slim

ARG MOSDEPTH_VERSION

LABEL maintainer="taffish@163.com"

COPY --from=fetch /opt/mosdepth /opt/mosdepth

RUN set -eux; \
    ln -sf /opt/mosdepth/bin/mosdepth /usr/local/bin/mosdepth; \
    ln -sf /opt/mosdepth/bin/mosdepth_d4 /usr/local/bin/mosdepth_d4; \
    command -v mosdepth >/dev/null; \
    command -v mosdepth_d4 >/dev/null; \
    command -v gzip >/dev/null; \
    command -v ldd >/dev/null; \
    mosdepth --version | grep -Fx "mosdepth ${MOSDEPTH_VERSION}" >/dev/null; \
    mosdepth --help 2>&1 | grep -F "Usage: mosdepth [options]" >/dev/null; \
    mosdepth_d4 --help 2>&1 | grep -F -- "--d4" >/dev/null; \
    { ldd "$(command -v mosdepth)" 2>&1 || true; } | grep -E "(not a dynamic executable|statically linked)" >/dev/null; \
    mkdir -p /tmp/mosdepth-check; \
    cd /tmp/mosdepth-check; \
    mosdepth -n out /opt/mosdepth/share/testdata/ovl.bam; \
    test -s out.mosdepth.summary.txt; \
    test -s out.mosdepth.global.dist.txt; \
    grep -F "MT	16569	80	0.00	0	1" out.mosdepth.summary.txt >/dev/null; \
    mosdepth --fast-mode out-fast /opt/mosdepth/share/testdata/ovl.bam; \
    test -s out-fast.per-base.bed.gz; \
    gzip -cd out-fast.per-base.bed.gz | grep -F "MT	6	42	2" >/dev/null; \
    rm -rf /tmp/mosdepth-check

ENV PATH=/opt/mosdepth/bin:${PATH}

WORKDIR /root

ENV TAFFISH_ENV=TAFFISH
ENV TAFFISH_NAME=mosdepth
