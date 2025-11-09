set dotenv-required

install:
    uv sync --all-extras --frozen
    @just install-hooks

@scan repo n out:
    uv run python cli.py scan --repo {{repo}} --n {{n}} --out {{out}}

@lint:
    uv run ruff check --select I --fix  # Include imports sorting
    uv run ruff format

@test:
    uv run pytest -vv



@install-hooks:
    uv run pre-commit install

@update-hooks:
    uv run pre-commit autoupdate


@docker-build:
    docker build -t git-scanner .

@docker-scan repo n out:
    docker run --rm \
        -v /tmp/reports:/home/app/reports \
        --env-file .env \
        git-scanner \
        scan --repo {{repo}} --n {{n}} --out reports/{{out}}

@docker-help:
    docker run --rm git-scanner --help

@docker-shell:
    docker run --rm -it \
        -v /tmp/reports:/home/app/reports \
        --env-file .env \
        --entrypoint bash \
        git-scanner
