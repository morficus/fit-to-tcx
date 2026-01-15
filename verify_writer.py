from converter.models import Activity, TrackPoint
from converter.writer import write_tcx_file
from datetime import datetime, timedelta
from pathlib import Path

def test_tcx_generation():
    start_time = datetime(2023, 1, 1, 12, 0, 0)
    
    tps = []
    for i in range(10):
        tps.append(TrackPoint(
            time=start_time + timedelta(seconds=i),
            latitude=37.7749 + (i * 0.0001),
            longitude=-122.4194 + (i * 0.0001),
            altitude_meters=10.0 + i,
            distance_meters=float(i * 5),
            heart_rate=140 + i,
            cadence=80 + (i%5),
            speed_mps=5.0
        ))
        
    activity = Activity(start_time=start_time, trackpoints=tps)
    
    out_path = Path("test_output.tcx")
    write_tcx_file(activity, out_path)
    
    print(f"Generated {out_path}")
    
    with open(out_path, 'r') as f:
        content = f.read()
        if "TrainingCenterDatabase" in content and "HeartRateBpm" in content:
            print("Verification PASSED: XML structure looks valid.")
        else:
            print("Verification FAILED: Content missing key tags.")
            print(content[:500])

if __name__ == "__main__":
    test_tcx_generation()
