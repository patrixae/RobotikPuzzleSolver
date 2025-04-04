# Lösung

![Python: 3.12](https://img.shields.io/badge/python-3.12-yellow)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![Typing: mypy](https://img.shields.io/badge/typing-mypy-yellowgreen)](https://github.com/python/mypy)
[![Linter: pylint](https://img.shields.io/badge/linting-pylint-yellowgreen)](https://github.com/pylint-dev/pylint)

## Formatter

We use the [`black`](https://github.com/psf/black) formatter.

Installation:

```bash
pip install black
```

Run:

```bash
make format
```

## Typing check

We use [`mypy`](https://github.com/python/mypy) for checking typing.

Installation:

```bash
pip install mypy
```

Run:

```bash
make typing
```

## Linting

We user [`pylint`](https://github.com/pylint-dev/pylint) for linting.

Installation:

```bash
pip install pylint
```

Run:

```bash
make linting
```

## Checking everything

All static checks can be run at once with:

```bash
make check
```

## Tests

All tests in the `./test` folder can be run with:

```bash
make test
```
