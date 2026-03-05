.PHONY: run test coverage install clean seed

run:
	flask --app app run

test:
	pytest -v

coverage:
	pytest --cov=. --cov-report=term-missing

install:
	python -m venv venv
	. venv/bin/activate && pip install -r requirements.txt

clean:
	rm -rf __pycache__ .pytest_cache instance/
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name '*.pyc' -delete 2>/dev/null || true

seed:
	rm -f instance/rentflow.db
	flask --app app run
