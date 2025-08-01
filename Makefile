.PHONY: install run run-api run-ui cli-correct cli-paraphrase benchmark clean

# Installation
install:
	pip install -r requirements.txt

# Running the application
run:
	python run.py

run-api:
	python run.py --api-only

run-ui:
	python run.py --ui-only

# CLI commands
cli-correct:
	python cli.py correct "This are an example sentence with error."

cli-paraphrase:
	python cli.py paraphrase "This is an example sentence to paraphrase." --type short

# Benchmarking
benchmark:
	python benchmarks/run_benchmarks.py

# Clean up
clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name "*.pyd" -delete
	find . -type f -name ".coverage" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	find . -type d -name "*.egg" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name ".coverage" -exec rm -rf {} +
	find . -type d -name "htmlcov" -exec rm -rf {} +
	find . -type d -name ".benchmarks" -exec rm -rf {} +
	rm -rf build/
	rm -rf dist/
	rm -rf .eggs/ 