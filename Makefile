.PHONY: help sync lint type test test-unit build up down logs ps compose-config nginx-health clean

UV ?= uv
DOCKER ?= docker

help:
	@echo "CinemaSeat scaffold commands:"
	@echo "  make sync            - Install workspace dependencies with uv"
	@echo "  make lint            - Run Ruff"
	@echo "  make type            - Run mypy"
	@echo "  make test            - Run pytest"
	@echo "  make compose-config  - Validate compose.yaml"
	@echo "  make build           - Build all Docker images"
	@echo "  make up              - docker compose up --build -d"
	@echo "  make down            - docker compose down"
	@echo "  make ps              - docker compose ps"
	@echo "  make logs            - docker compose logs --tail=50"
	@echo "  make nginx-health    - curl http://localhost:8080/health"
	@echo "  make clean           - Remove volumes and local venv"

sync:
	$(UV) sync

lint:
	$(UV) run ruff check .

type:
	$(UV) run mypy services packages

test:
	$(UV) run pytest

compose-config:
	$(DOCKER) compose config

build:
	$(DOCKER) compose build

up:
	$(DOCKER) compose up --build -d

down:
	$(DOCKER) compose down

ps:
	$(DOCKER) compose ps

logs:
	$(DOCKER) compose logs --tail=50

nginx-health:
	curl -fsS http://localhost:8080/health

clean:
	-$(DOCKER) compose down -v
	-rm -rf .venv .ruff_cache .mypy_cache .pytest_cache