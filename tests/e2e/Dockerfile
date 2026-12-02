FROM python:3.12.15-slim-bookworm@sha256:6a0e06f5ba0b373d051aabd3fffb9b873f27f9a2a3a14bcbe37dee6f0e3bbc70 AS runner

RUN apt-get update \
    && apt-get install -y --no-install-recommends git \
    && rm -rf /var/lib/apt/lists/*

# Numeric id, so the suite runs unprivileged like a real user of the tool.
RUN useradd --uid 65532 --create-home --shell /bin/sh tester

WORKDIR /workspace/tests/e2e

# Test dependencies come before the wheel so they stay cached between builds.
COPY tests/e2e/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# build/build.sh passes the exact wheel it just built or found in dist/. Naming
# one file means a stale wheel in dist/ can never be installed. The pins act as
# constraints so the wheel's PyYAML range cannot move the pinned version.
ARG MILHOUSE_WHEEL
COPY dist/${MILHOUSE_WHEEL} /tmp/${MILHOUSE_WHEEL}
RUN pip install --no-cache-dir -c requirements.txt /tmp/${MILHOUSE_WHEEL} \
    && rm -f /tmp/${MILHOUSE_WHEEL}

COPY --chown=tester:tester tests/e2e/ .

USER 65532:65532

# The cache is useless in a throwaway container and the workdir is not writable.
# Every test builds its own tmp_path and HOME, so they share nothing and can run
# on one worker per CPU.
CMD ["pytest", "-p", "no:cacheprovider", "-n", "auto"]
