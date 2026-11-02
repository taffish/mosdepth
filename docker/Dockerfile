# The base is content-pinned; registry availability is still external. Refresh
# this digest deliberately in a successor and rerun the native/backend gates.
ARG BASE_IMAGE=debian:12-slim@sha256:99c0b25c46d0214d5a2091092e7908907dcaecd6a962cde0ac700acee222b6f3
FROM ${BASE_IMAGE} AS fetch
ARG TARGETARCH
ARG MOSDEPTH_TAG=v0.3.15
ARG MOSDEPTH_SHA256=8abd890f5ceeddebc10315cfdef5b909713be4fb67610b7d089f4dc25cf0cde2
ARG MOSDEPTH_D4_SHA256=bea717e15099774717e0ca03f996cf72a33d0134f292b5cb2f75368d57866ca0
ARG MOSDEPTH_SOURCE_SHA256=7fc4bacd5cd1fecad76c93f08921e32efaad2ebabccd7a65e6f4fdf9095ea08e
ARG PLOTLY_VERSION=2.35.2
ARG PLOTLY_SHA256=138c2e81014b979dc00867a93da55b7605a17495ee78dd7afb433b7f021dfcfa
ARG PLOTLY_LICENSE_SHA256=67a26cf80f03ff388f26945dfc1f6caed1a0746ff43871190339b3aee49b94bb
ENV DEBIAN_FRONTEND=noninteractive

# Debian repositories are rolling within bookworm: package revisions and URL
# availability can change. These are fetch-stage tools, not a frozen apt lock.
# On a repository failure, review its current metadata; never bypass checksums.
RUN test "${TARGETARCH}" = amd64 \
 && apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates curl file \
 && rm -rf /var/lib/apt/lists/*
WORKDIR /tmp/build

# Official release assets may disappear or be replaced. SHA256 must match the
# reviewed release; re-audit provenance before changing a URL or checksum.
RUN set -eu; \
    curl --fail --location --retry 3 --output mosdepth \
      "https://github.com/brentp/mosdepth/releases/download/${MOSDEPTH_TAG}/mosdepth"; \
    echo "${MOSDEPTH_SHA256}  mosdepth" | sha256sum -c -; \
    curl --fail --location --retry 3 --output mosdepth_d4 \
      "https://github.com/brentp/mosdepth/releases/download/${MOSDEPTH_TAG}/mosdepth_d4"; \
    echo "${MOSDEPTH_D4_SHA256}  mosdepth_d4" | sha256sum -c -; \
    curl --fail --location --retry 3 --output mosdepth.tar.gz \
      "https://codeload.github.com/brentp/mosdepth/tar.gz/refs/tags/${MOSDEPTH_TAG}"; \
    echo "${MOSDEPTH_SOURCE_SHA256}  mosdepth.tar.gz" | sha256sum -c -; \
    for bin in mosdepth mosdepth_d4; do \
      file "$bin" > "$bin.file"; \
      grep -F 'x86-64' "$bin.file"; grep -F 'statically linked' "$bin.file"; \
    done; \
    mkdir -p /opt/mosdepth/bin /opt/mosdepth/share/doc/mosdepth /opt/mosdepth/share/licenses/mosdepth /tmp/source; \
    install -m 0755 mosdepth mosdepth_d4 /opt/mosdepth/bin/; \
    tar -xzf mosdepth.tar.gz -C /tmp/source --strip-components=1; \
    install -m 0644 /tmp/source/LICENSE /opt/mosdepth/share/licenses/mosdepth/LICENSE; \
    install -m 0644 /tmp/source/README.md /tmp/source/CHANGES.md /opt/mosdepth/share/doc/mosdepth/; \
    echo '2ed07de7e6969699ca0c0f2bdaa5aaa5cae0ccb2297d3eace80a78733ba0bb4b  /tmp/source/scripts/plot-dist.py' | sha256sum -c -; \
    install -m 0644 /tmp/source/scripts/plot-dist.py /opt/mosdepth/share/doc/mosdepth/plot-dist.upstream.py; \
    cp -R /tmp/source/tests /opt/mosdepth/share/testdata; \
    find /opt/mosdepth -type d -exec chmod 0755 {} +; \
    find /opt/mosdepth/share -type f -exec chmod 0644 {} +

# Plotly's basic bundle is sufficient for the upstream line traces. This fixed
# 2.x runtime retains the upstream layout API; the CDN is build-only, never a
# report dependency. If assets drift/disappear, re-audit rather than weaken SHA.
RUN mkdir -p /opt/mosdepth/share/plotly /opt/mosdepth/share/licenses/plotly \
 && curl --fail --location --retry 3 --output /opt/mosdepth/share/plotly/plotly-basic-${PLOTLY_VERSION}.min.js \
      "https://cdn.plot.ly/plotly-basic-${PLOTLY_VERSION}.min.js" \
 && echo "${PLOTLY_SHA256}  /opt/mosdepth/share/plotly/plotly-basic-${PLOTLY_VERSION}.min.js" | sha256sum -c - \
 && curl --fail --location --retry 3 --output /opt/mosdepth/share/licenses/plotly/LICENSE \
      "https://raw.githubusercontent.com/plotly/plotly.js/v${PLOTLY_VERSION}/LICENSE" \
 && echo "${PLOTLY_LICENSE_SHA256}  /opt/mosdepth/share/licenses/plotly/LICENSE" | sha256sum -c - \
 && chmod 0755 /opt/mosdepth/share/plotly /opt/mosdepth/share/licenses/plotly \
 && chmod 0644 /opt/mosdepth/share/plotly/* /opt/mosdepth/share/licenses/plotly/LICENSE

FROM ${BASE_IMAGE}
LABEL maintainer="taffish@163.com"
# Runtime Python is needed only by the upstream standalone plotting script.
# Debian package revisions follow bookworm repositories and can drift; no apt
# snapshot/reproducible-byte claim is made. Source/Plotly pins remain mandatory.
RUN apt-get update \
 && apt-get install -y --no-install-recommends python3 \
 && rm -rf /var/lib/apt/lists/*
COPY --from=fetch /opt/mosdepth /opt/mosdepth
COPY --chmod=0644 docker/mosdepth-smoke.sh /opt/mosdepth/share/taffish/smoke.sh
COPY --chmod=0644 docker/plot-smoke.py /opt/mosdepth/share/taffish/plot-smoke.py
COPY --chmod=0755 docker/plot-dist.py /opt/mosdepth/bin/plot-dist.py
ENV PATH=/opt/mosdepth/bin:${PATH}

# Keep build-time checks short and deterministic. Full BAM/CRAM/D4, negative
# cases and backend checks run after the image is built, not in the Dockerfile.
RUN chmod 0755 /opt /opt/mosdepth /opt/mosdepth/share /opt/mosdepth/share/taffish \
 && sh /opt/mosdepth/share/taffish/smoke.sh identity \
 && sh /opt/mosdepth/share/taffish/smoke.sh summary
WORKDIR /root
ENV TAFFISH_ENV=TAFFISH
ENV TAFFISH_NAME=mosdepth
