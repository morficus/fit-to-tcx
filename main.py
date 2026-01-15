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
    input_fit: Path = typer.Argument(..., exists=True, help="Path to the input FIT file"),
    output_tcx: Path = typer.Option(None, help="Path to the output TCX file. Defaults to input filename with .tcx extension")
):
    """
    Convert a Garmin FIT file to a TCX file.
    """
    if output_tcx is None:
        output_tcx = input_fit.with_suffix(".tcx")
    
    try:
        typer.echo(f"Reading {input_fit}...")
        activity = read_fit_file(input_fit)
        
        typer.echo(f"Found activity with {len(activity.trackpoints)} trackpoints started at {activity.start_time}")
        
        typer.echo(f"Writing to {output_tcx}...")
        write_tcx_file(activity, output_tcx)
        
        typer.echo("Done!")
        
    except Exception as e:
        typer.echo(f"Error: {e}", err=True)
        # In debug mode we might want to raise
        # raise e
        sys.exit(1)

if __name__ == "__main__":
    app()
