FROM python:3.13-slim

RUN apt-get update \
    && apt-get install -y curl git \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

RUN useradd --create-home --shell /bin/bash app

WORKDIR /home/app

COPY pyproject.toml uv.lock ./

COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

COPY app/ ./app/
COPY cli.py ./

RUN uv sync --frozen --no-install-project

RUN chown -R app:app /home/app

USER app

ENTRYPOINT ["uv", "run", "python", "cli.py"]
