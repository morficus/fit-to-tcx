import fitdecode
from typing import Optional, Any
from pathlib import Path
from datetime import datetime
from .models import Activity, TrackPoint

def _semicircles_to_degrees(semicircles: Optional[int]) -> Optional[float]:
    if semicircles is None:
        return None
    return semicircles * (180.0 / 2**31)

def read_fit_file(file_path: Path) -> Activity:
    activity = None
    trackpoints = []
    
    with fitdecode.FitReader(str(file_path)) as reader:
        for frame in reader:
            if isinstance(frame, fitdecode.FitDataMessage):
                if frame.name == 'record':
                    # Extract fields
                    # fitdecode fields accessible by name
                    
                    # Helper to get value
                    def get_val(name: str) -> Any:
                        return frame.get_value(name, fallback=None)

                    timestamp = get_val('timestamp')
                    if not timestamp:
                        continue

                    # Lat/Lon are often in semicircles
                    lat = _semicircles_to_degrees(get_val('position_lat'))
                    lon = _semicircles_to_degrees(get_val('position_long'))
                    
                    tp = TrackPoint(
                        time=timestamp,
                        latitude=lat,
                        longitude=lon,
                        altitude_meters=get_val('altitude'),
                        distance_meters=get_val('distance'),
                        heart_rate=get_val('heart_rate'),
                        cadence=get_val('cadence'),
                        speed_mps=get_val('speed'),
                        power_watts=get_val('power')
                    )
                    trackpoints.append(tp)
                
                elif frame.name == 'session':
                    # Can extract sport or overall stats here if needed
                    # sport = frame.get_value('sport')
                    pass
    
    if not trackpoints:
        # Fallback if no records found or strict parsing needed
        start_time = datetime.now() 
    else:
        start_time = trackpoints[0].time

    activity = Activity(
        start_time=start_time,
        trackpoints=trackpoints
    )
    
    return activity
