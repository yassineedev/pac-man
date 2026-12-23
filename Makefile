PYTHON = python3

.PHONY: install run debug clean lint test package publish

install:
	$(PYTHON) -m pip install -r requirements.txt

run:
	$(PYTHON) pac-man.py config.json

debug:
	$(PYTHON) -m pdb pac-man.py config.json

package:
	$(PYTHON) package.py

# Usage: make publish ITCH_TARGET=your-user/pac-man
publish: package
	$(PYTHON) package.py --publish "$(ITCH_TARGET)"

clean:
	rm -rf build dist
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
	find . -type f -name '*.pyc' -delete

lint:
	$(PYTHON) -m flake8 . --extend-exclude=venv,.venv,mazegenerator
	$(PYTHON) -m mypy . \
		--config-file mypy.ini \
		--warn-return-any \
		--warn-unused-ignores \
		--ignore-missing-imports \
		--disallow-untyped-defs \
		--check-untyped-defs