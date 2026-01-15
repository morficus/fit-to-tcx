from datetime import datetime
from converter.models import Activity, TrackPoint

def test_trackpoint_creation():
    dt = datetime(2023, 1, 1, 10, 0, 0)
    tp = TrackPoint(time=dt, latitude=10.0, longitude=20.0)
    
    assert tp.time == dt
    assert tp.latitude == 10.0
    assert tp.longitude == 20.0
    assert tp.altitude_meters is None
    assert tp.heart_rate is None

def test_activity_creation():
    dt = datetime(2023, 1, 1, 10, 0, 0)
    tp = TrackPoint(time=dt)
    activity = Activity(start_time=dt, trackpoints=[tp])
    
    assert activity.start_time == dt
    assert len(activity.trackpoints) == 1
    assert activity.trackpoints[0] == tp
    assert activity.sport == "Biking"
