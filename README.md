# Fit 2 TCX

Python script to convert Garmin FIT files into TCX files so they can be easily analyzed by other tools.

## Usage

You can run the script using `uv` to process a directory of FIT files.

```bash
uv run python main.py convert <INPUT_DIRECTORY> [--output-dir <OUTPUT_DIRECTORY>]
```

### Examples

**Convert all files in the `samples` directory and save them to `output`:**

```bash
uv run python main.py convert samples --output-dir output
```

**Convert all files in the current directory:**

```bash
uv run python main.py convert .
```

The script will automatically create the output directory if it does not exist.
