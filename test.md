# Testing Guide

A short guide to running and writing tests for this project.

## Table of Contents

- [Overview](#overview)
- [Prerequisites](#prerequisites)
- [Setup](#setup)
- [Running Tests](#running-tests)
- [Test Structure](#test-structure)
- [Writing Tests](#writing-tests)
- [Test Reports and Coverage](#test-reports-and-coverage)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)

## Overview

This document describes how to set up the environment, run the test suite, and add new tests. Types of tests covered:

| Type        | Purpose                                      | Location           |
|-------------|----------------------------------------------|--------------------|
| Unit        | Verify individual functions and classes      | `tests/unit/`      |
| Integration | Verify components working together           | `tests/integration/` |
| End-to-End  | Verify full user workflows                   | `tests/e2e/`       |

## Prerequisites

- Git
- A supported runtime (e.g., Python 3.10+ or Node.js 18+)
- A package manager (`pip` / `npm`)

## Setup

```bash
# 1. Clone the repository
git clone <repository-url>
cd <project-directory>

# 2. Install dependencies
pip install -r requirements.txt    # Python
# npm install                      # Node.js

# 3. (Optional) Copy the sample environment file
cp .env.example .env
```

## Running Tests

Run the full suite:

```bash
pytest            # Python
# npm test        # Node.js
```

Run a specific category or file:

```bash
pytest tests/unit/
pytest tests/unit/test_example.py
pytest -k "test_name"             # match by name
```

Useful flags:

| Flag        | Description                     |
|-------------|---------------------------------|
| `-v`        | Verbose output                  |
| `-x`        | Stop at first failure           |
| `--lf`      | Re-run last failed tests        |
| `-s`        | Show print/log output           |

## Test Structure

```
project/
├── src/
└── tests/
    ├── unit/
    ├── integration/
    ├── e2e/
    ├── fixtures/        # Shared test data
    └── conftest.py      # Shared setup/config
```

## Writing Tests

Guidelines:

1. Name test files `test_<module>.py` and test functions `test_<behavior>`.
2. Keep each test focused on one behavior.
3. Follow the Arrange → Act → Assert pattern.
4. Avoid dependencies between tests; each should run independently.
5. Mock external services (network, databases) in unit tests.

Example:

```python
def test_add_returns_sum():
    # Arrange
    a, b = 2, 3

    # Act
    result = add(a, b)

    # Assert
    assert result == 5
```

## Test Reports and Coverage

```bash
pytest --cov=src --cov-report=term-missing
pytest --cov=src --cov-report=html     # open htmlcov/index.html
```

Target: **80%+** coverage on new code.

## Troubleshooting

| Problem                          | Fix                                                  |
|----------------------------------|------------------------------------------------------|
| `ModuleNotFoundError`            | Re-run dependency install; check your virtual env    |
| Tests pass locally, fail in CI   | Compare runtime versions and environment variables   |
| Flaky tests                      | Check for shared state, timing, or ordering issues   |

## Contributing

1. Create a feature branch.
2. Add or update tests alongside your code changes.
3. Make sure the full suite passes before opening a pull request.

## License

Specify your license here (e.g., MIT).
