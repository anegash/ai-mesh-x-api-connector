.PHONY: help install test lint format run dev clean

help:
	@echo "Available commands:"
	@echo "  install    - Install dependencies with Poetry"
	@echo "  test       - Run tests with pytest"
	@echo "  lint       - Run linting with ruff and mypy"
	@echo "  format     - Format code with black"
	@echo "  run        - Run the API server in production mode"
	@echo "  dev        - Run the API server in development mode"
	@echo "  clean      - Clean up cache files"

install:
	poetry install

test:
	poetry run pytest tests/ -v

lint:
	poetry run ruff check src/ tests/
	poetry run mypy src/

format:
	poetry run black src/ tests/
	poetry run ruff check --fix src/ tests/

run:
	poetry run uvicorn src.x_api.app:app --host 0.0.0.0 --port 8000

dev:
	poetry run uvicorn src.x_api.app:app --host 0.0.0.0 --port 8000 --reload

clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true