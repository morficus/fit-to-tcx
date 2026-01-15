import pytest
from pathlib import Path
from converter.reader import read_fit_file

SAMPLES_DIR = Path(__file__).parent.parent / "samples"

def test_read_sample_file_1():
    fit_path = SAMPLES_DIR / "474538244963336194.fit"
    if not fit_path.exists():
        pytest.skip(f"Sample file {fit_path} not found")
        
    activity = read_fit_file(fit_path)
    
    assert activity is not None
    assert activity.start_time is not None
    assert len(activity.trackpoints) > 0
    
    # Check first trackpoint has reasonable data
    tp = activity.trackpoints[0]
    assert tp.time is not None
    # This file appears to be indoor/no-gps, so we don't assert coordinates
    # has_coords = ...
    
def test_read_sample_file_2():
    fit_path = SAMPLES_DIR / "474700605464543337.fit"
    if not fit_path.exists():
        pytest.skip(f"Sample file {fit_path} not found")

    activity = read_fit_file(fit_path)
    
    assert activity is not None
    assert len(activity.trackpoints) > 0
