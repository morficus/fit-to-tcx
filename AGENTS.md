# AGENTS.md

## Project Context

- **Description:** A Python CLI tool for converting Garmin FIT files (binary) to TCX (XML).
- **Tech Stack:** Python 3.12+, `uv` for environment/package management.
- **Key Libraries:** `fitdecode` (parsing), `lxml` (XML generation), `typer` (CLI), `pytest` (testing), `ruff` (linting/formatting).

## Commands

```bash
# Setup & Maintenance
uv sync                  # Install all dependencies and sync lockfile
uv add <package>         # Use only this to add dependencies

# Execution
uv run main.py convert <input_dir> [--output-dir <path>]

# Quality Control
uv run pytest            # Run all tests
uv run ruff check .      # Lint check
uv run ruff format .     # Format code

```

## Architecture

The project follows a linear pipeline:
**FIT Source** `reader.py` `models.py` (`Activity`/`TrackPoint`) `writer.py` **TCX Output**

- `converter/models.py`: The "Source of Truth" for data structures.
- `converter/reader.py`: Handles binary extraction and coordinate math.
- `converter/writer.py`: Handles XML namespacing and schema compliance.

## Guiding Principles

- **Workflow:** Always prefix commands with `uv run`. Never use `pip` or `venv` directly.
- **Type Safety:** All new functions and classes **must** include Python type hints.
- **Coordinate Conversion:** Garmin semicircles must be converted to decimal degrees using:

- **XML Standards:** Use `lxml.etree` for all XML construction. Ensure the `TrainingCenterDatabase_v2` namespace is correctly applied to the root element.
- **Error Handling:** Catch specific binary parsing errors from `fitdecode`. If a file is corrupt, log the error and continue to the next file in the directory rather than crashing the process.

## Code Style

- Follow PEP 8 via `ruff` defaults.
- Use f-strings for string interpolation.
- Maintain a clear separation between CLI logic (in `main.py`) and transformation logic (in `converter/`).

## Contributor / Agent Workflow

When making changes:

1. `uv sync`
2. `uv run ruff format .`
3. `uv run ruff check .`
4. `uv run pytest`

Rules:

- Any change to parsing or XML output must include/adjust tests.
- Keep conversions deterministic (stable ordering, stable formatting).
- Prefer small changes; avoid refactors without tests.

## Data Conversions

### Garmin semicircles → decimal degrees

Garmin stores coordinates in "semicircles" (signed 32-bit int).
Convert using:

`degrees = semicircles * 180.0 / 2**31`

Behavior:

- If lat/lon is missing/None, omit `<Position>` for that TrackPoint.
- Preserve sign and float precision (don’t round early).

## Error Handling & Exit Codes

- Catch `fitdecode` decode/parsing errors (and I/O errors) per-file.
- Log errors to stderr with filename + error.
- Continue processing the directory.
- Exit code:
  - 0 if all files converted successfully
  - 1 if any file failed (but still process all files)
