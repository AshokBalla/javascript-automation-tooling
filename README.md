# js-automation-utils

Reusable Node.js helpers for API interactions, retries, filesystem operations, seeded test data, and assertion ergonomics.

## Highlights

- Node.js standard library first
- No hard dependency on a single test runner
- Composable utility modules

## Getting Started

```bash
npm test
npm run test:examples
```

## Project Structure

- `src/`
- `utils/`
- `examples/`
- `tests/`

## Reporting

- HTML, JSON, and screenshot/video friendly output paths are pre-created.
- CI examples publish artifacts and preserve failure diagnostics.

## Contribution Guide

1. Create a branch from `develop`.
2. Keep helpers reusable and environment-driven.
3. Add or update validation tests with every framework change.
4. Document any new test data, report artifacts, and CI behavior.

## Notes

- The repository intentionally avoids framework lock-in.
- - 2023: created focused repository split for Reusable JavaScript helpers for automation-heavy repositories.

## Career Evolution & Historical Tests
The `original-tests` directory contains historical test suites and experiments from earlier stages of this project's lifecycle (2023-2025). This folder is preserved to demonstrate the evolution from initial test scripts to the modern, scalable framework architecture seen in the current `tests/` and `src/` directories.
