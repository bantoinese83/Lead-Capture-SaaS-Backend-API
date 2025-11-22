.PHONY: help install setup dev test test-coverage test-html lint format type-check quality migrate migrate-create run clean

# Default target
help:
	@echo "Lead Capture SaaS - Makefile Commands"
	@echo ""
	@echo "Setup:"
	@echo "  make install          - Install dependencies"
	@echo "  make setup            - Complete setup (install + migrate)"
	@echo ""
	@echo "Development:"
	@echo "  make dev              - Run development server"
	@echo "  make run              - Run production server"
	@echo ""
	@echo "Testing:"
	@echo "  make test             - Run all tests"
	@echo "  make test-coverage    - Run tests with coverage report"
	@echo "  make test-html        - Generate HTML coverage report"
	@echo ""
	@echo "Code Quality:"
	@echo "  make lint             - Run linter (Ruff)"
	@echo "  make format           - Format code (Ruff)"
	@echo "  make type-check       - Run type checker (MyPy)"
	@echo "  make quality          - Run all quality checks"
	@echo ""
	@echo "Database:"
	@echo "  make migrate          - Run database migrations"
	@echo "  make migrate-create    - Create new migration"
	@echo ""
	@echo "Cleanup:"
	@echo "  make clean            - Remove cache files and coverage reports"

# Setup
install:
	pip install -r requirements.txt

setup: install migrate
	@echo "Setup complete! Run 'make dev' to start the server."

# Development
dev:
	uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

run:
	uvicorn app.main:app --host 0.0.0.0 --port 8000

# Testing
test:
	pytest tests/ -v

test-coverage:
	pytest tests/ --cov=app --cov-report=term-missing --cov-report=xml

test-html:
	pytest tests/ --cov=app --cov-report=html
	@echo "Coverage report generated in htmlcov/index.html"

# Code Quality
lint:
	ruff check app/ tests/

format:
	ruff format app/ tests/

type-check:
	mypy app/

quality: lint format type-check
	@echo "All quality checks passed!"

# Database
migrate:
	alembic upgrade head

migrate-create:
	@echo "Usage: alembic revision --autogenerate -m 'Your migration message'"
	@echo "Or provide message as argument: make migrate-create MSG='your message'"
	@if [ -z "$(MSG)" ]; then \
		read -p "Migration message: " msg; \
		alembic revision --autogenerate -m "$$msg"; \
	else \
		alembic revision --autogenerate -m "$(MSG)"; \
	fi

# Cleanup
clean:
	find . -type d -name __pycache__ -exec rm -r {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type d -name "*.egg-info" -exec rm -r {} + 2>/dev/null || true
	rm -rf .pytest_cache
	rm -rf .mypy_cache
	rm -rf htmlcov
	rm -rf coverage.xml
	rm -rf .coverage
	@echo "Cleanup complete!"

