# SCALE — Coding Standards

## 1. Purpose

This document defines the coding conventions and engineering practices followed throughout SCALE.

All contributors should follow these standards to maintain consistency, readability, reliability, and long-term maintainability.

## 2. Python Version

- Python 3.14 or newer is required for the initial project configuration.
- Code should use supported Python language features.
- Dependencies must be declared and managed explicitly.

## 3. Code Formatting

SCALE uses Ruff for Python formatting.

Rules:
- Maximum line length: 100 characters.
- Use four spaces for indentation.
- Avoid unnecessary whitespace.
- Keep formatting consistent across the repository.
- Run `ruff format` before submitting changes.

Verification:

```bash
ruff format --check .
```

## 4. Linting

Ruff is used to detect common code-quality issues.

The configured rule groups include:

- E: pycodestyle errors.
- F: Pyflakes checks.
- I: Import sorting.
- UP: Python modernization checks.
- B: flake8-bugbear checks.

Verification:

```bash
ruff check .
```

## 5. Naming Conventions

Follow standard Python naming conventions:

| Element | Convention | Example |
|---|---|---|
| Variables | snake_case | batch_size |
| Functions | snake_case | calculate_latency |
| Classes | PascalCase | BenchmarkEngine |
| Constants | UPPER_SNAKE_CASE | DEFAULT_TIMEOUT |
| Modules | snake_case | workload_profiler.py |

Names should describe their purpose rather than implementation details.

## 6. Type Hints

- Use type hints for function parameters and return values.
- Prefer explicit types for public interfaces.
- Avoid unnecessary use of Any.
- Use appropriate collection and optional types.
- Keep interfaces understandable and predictable.

Example:

```python
def calculate_latency(start_time: float, end_time: float) -> float:
    return end_time - start_time
```

## 7. Documentation

- Public classes and functions should have meaningful docstrings.
- Explain non-obvious algorithms and design decisions.
- Keep comments focused on why something is done.
- Update documentation when behavior or interfaces change.

## 8. Error Handling

- Use specific exception types.
- Avoid silently swallowing exceptions.
- Provide useful error messages.
- Validate external inputs at system boundaries.
- Do not expose secrets or sensitive configuration in error messages.

## 9. Logging

- Use Python's logging module.
- Avoid using print statements for application logging.
- Include useful contextual information.
- Do not log credentials, access tokens, or sensitive user data.

## 10. Modular Design

- Keep modules focused on clearly defined responsibilities.
- Avoid unnecessary coupling between components.
- Prefer dependency injection where it improves testability.
- Define stable interfaces between major components.
- Avoid creating abstractions without a clear engineering need.

## 11. Configuration and Secrets

- Keep environment-specific configuration outside application logic.
- Never commit passwords, tokens, or API keys.
- Use environment variables or an appropriate secrets-management mechanism.
- Provide safe defaults where practical.
- Validate required configuration during application startup.

## 12. Testing Expectations

- Add tests for new functionality.
- Include regression tests for corrected defects.
- Test important boundary conditions.
- Avoid tests that depend on uncontrolled external services.
- Keep tests deterministic wherever practical.

## 13. Performance Engineering

Because SCALE focuses on AI inference performance:

- Avoid making performance claims without measurements.
- Separate benchmark setup time from measured execution time.
- Record relevant hardware and software configuration.
- Account for warm-up iterations where applicable.
- Make benchmark conditions reproducible.
- Avoid introducing performance optimizations without evidence.

## 14. Pull Request Quality

Before opening a Pull Request, contributors should:

1. Run Ruff formatting checks.
2. Run Ruff linting.
3. Run the automated test suite.
4. Review their own changes.
5. Update relevant documentation.
6. Explain significant design or performance trade-offs.

## 15. General Engineering Principles

- Prefer simplicity over unnecessary complexity.
- Write code that can be tested independently.
- Keep responsibilities clearly separated.
- Make failures visible and understandable.
- Optimize based on profiling evidence.
- Maintain backward compatibility where practical.