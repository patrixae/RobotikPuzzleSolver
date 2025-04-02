.PHONY: check, format, typing, linting, check-format, test

check: format typing linting

format:
	@black --line-length=100 puzzle_solver

typing:
	@mypy puzzle_solver

linting:
	@pylint --source-roots=. \
		--disable=too-few-public-methods,fixme,too-many-locals,missing-function-docstring,missing-module-docstring,missing-class-docstring \
		puzzle_solver

check-format:
	@black --line-length=100 --check --diff puzzle_solver

test:
	@python -m pytest test
