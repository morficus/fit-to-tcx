from datetime import datetime, timedelta
from pathlib import Path
from converter.models import Activity, TrackPoint
from converter.writer import write_tcx_file
import pytest

def test_write_tcx(tmp_path):
    start_time = datetime(2023, 1, 1, 12, 0, 0)
    
    tps = []
    for i in range(5):
        tps.append(TrackPoint(
            time=start_time + timedelta(seconds=i),
            latitude=37.7749,
            longitude=-122.4194,
            altitude_meters=10.0,
            distance_meters=float(i * 5),
            heart_rate=140,
            cadence=80,
            speed_mps=5.0
        ))
        
    activity = Activity(start_time=start_time, trackpoints=tps)
    
    out_path = tmp_path / "test.tcx"
    write_tcx_file(activity, out_path)
    
    assert out_path.exists()
    
    content = out_path.read_text()
    assert "TrainingCenterDatabase" in content
    assert "Activity" in content
    assert "Trackpoint" in content
    assert "HeartRateBpm" in content
    assert "37.7749" in content
