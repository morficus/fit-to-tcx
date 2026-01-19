import typer
from pathlib import Path
from converter.reader import read_fit_file
from converter.writer import write_tcx_file
import sys

app = typer.Typer()

@app.command()
def version():
    """Print version."""
    typer.echo("0.1.0")

@app.command()
def convert(
    input_dir: Path = typer.Argument(..., exists=True, file_okay=False, dir_okay=True, help="Directory containing input FIT files"),
    output_dir: Path = typer.Option(None, file_okay=False, dir_okay=True, help="Directory to save output TCX files. Defaults to input directory")
):
    """
    Convert all Garmin FIT files in a directory to TCX files.
    """
    # If output_dir is provided, create it if it doesn't exist
    if output_dir:
        output_dir.mkdir(parents=True, exist_ok=True)
    
    fit_files = list(input_dir.glob("*.fit"))
    if not fit_files:
        typer.echo(f"No .fit files found in {input_dir}")
        return

    typer.echo(f"Found {len(fit_files)} FIT files in {input_dir}")

    for input_fit in fit_files:
        try:
            # Determine output path
            if output_dir:
                output_tcx = output_dir / input_fit.with_suffix(".tcx").name
            else:
                output_tcx = input_fit.with_suffix(".tcx")

            typer.echo(f"Processing {input_fit.name} -> {output_tcx.name}...")
            
            activity = read_fit_file(input_fit)
            # typer.echo(f"  Found activity with {len(activity.trackpoints)} trackpoints started at {activity.start_time}")
            
            write_tcx_file(activity, output_tcx)
            
        except Exception as e:
            typer.echo(f"Error processing {input_fit.name}: {e}", err=True)
            continue
            
    typer.echo("Done!")

if __name__ == "__main__":
    app()
