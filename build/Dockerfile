FROM ghcr.io/astral-sh/uv:0.9.30-python3.12-bookworm-slim@sha256:e5b65587bce7de595f299855d7385fe7fca39b8a74baa261ba1b7147afa78e58 AS build

ARG BUILD_VER

WORKDIR /workspace

RUN apt-get update \
    && apt-get install -y --no-install-recommends git \
    && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-install-project

COPY . .

RUN uv run ruff format --check
RUN uv run ruff check
RUN uv run mypy
RUN uv run pytest -n auto tests/unit
RUN uv version ${BUILD_VER}
RUN uv build

#---------------------------------------------------------------------
FROM scratch AS export

COPY --from=build /workspace/dist/ .