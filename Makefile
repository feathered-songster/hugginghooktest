.PHONY: install run lint format check

install:
	pip install -r requirements.txt

run:
	# uvicorn app:app --host 0.0.0.0 --port 7860 --reload  ==> use this if you remove the app.launch
	python app.py

lint:
	ruff check .

format:
	ruff format .

check:
	ruff check --fix .
	ruff format .
