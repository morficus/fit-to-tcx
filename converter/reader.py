import fitdecode
from typing import Optional, Any
from pathlib import Path
from datetime import datetime
from .models import Activity, TrackPoint, Lap

def _semicircles_to_degrees(semicircles: Optional[int]) -> Optional[float]:
    if semicircles is None:
        return None
    return semicircles * (180.0 / 2**31)

def read_fit_file(file_path: Path) -> Activity:
    laps = []
    current_lap_trackpoints = []
    
    # Activity level data
    sport = "Other"
    start_time = None

    # Helper to map sport
    def map_sport(fit_sport: Optional[str], sub_sport: Optional[str]) -> str:
        if fit_sport == "cycling":
            return "Biking"
        elif fit_sport == "running":
            return "Running"
        # "training", "fitness_equipment", etc map to Other for basic TCX
        return "Other"

    # We need to collect all messages first to process them in order usually, 
    # but fitdecode yields them in file order. 
    # Valid TCX needs Laps containing Trackpoints.
    # FIT files usually have:
    # Record, Record, ... Lap, Record, Record ... Lap
    # OR 
    # Lap, Lap (summary) ... but Trackpoints are associated by timestamp.
    # A simpler approach for single-activity FITs:
    # Collect all laps and all records. Assign records to Laps based on timestamps.
    
    all_laps_data = []
    all_records = []
    
    with fitdecode.FitReader(str(file_path)) as reader:
        for frame in reader:
            if isinstance(frame, fitdecode.FitDataMessage):
                if frame.name == 'record':
                    # Extract fields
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
                    all_records.append(tp)
                
                elif frame.name == 'lap':
                    # Capture lap data
                    all_laps_data.append({
                        'start_time': frame.get_value('start_time'),
                        'timestamp': frame.get_value('timestamp'), # end time usually
                        'total_time': frame.get_value('total_timer_time', fallback=0.0),
                        'distance': frame.get_value('total_distance', fallback=0.0),
                        'calories': frame.get_value('total_calories'),
                        'reps': frame.get_value('total_cycles') # often maps to reps in strength
                    })

                elif frame.name == 'session':
                    fit_sport = frame.get_value('sport')
                    fit_sub_sport = frame.get_value('sub_sport')
                    sport = map_sport(fit_sport, fit_sub_sport)
                    if not start_time:
                         start_time = frame.get_value('start_time')
    
    # If no laps found, create one giant lap
    if not all_laps_data:
        if all_records:
            start = all_records[0].time
            end = all_records[-1].time
            all_laps_data.append({
                'start_time': start,
                'timestamp': end,
                'total_time': (end - start).total_seconds(),
                'distance': all_records[-1].distance_meters or 0.0,
                'calories': None,
                'reps': None
            })
    
    # Assign records to laps
    # Sort records just in case
    all_records.sort(key=lambda x: x.time)
    
    # Create Lap objects
    final_laps = []
    
    # Ensure we have a start time for activity
    if not start_time and all_records:
        start_time = all_records[0].time
    elif not start_time:
        start_time = datetime.now()

    for lap_data in all_laps_data:
        l_start = lap_data['start_time']
        l_end = lap_data['timestamp']
        
        # Filter records belonging to this lap (inclusive start, exclusive end for safety, 
        # or just simple time window)
        # Note: FIT timestamps are UTC.
        
        # Depending on device, lap start_time might be slightly off record times.
        # We'll simple grab all records >= l_start and <= l_end
        
        lap_tps = [r for r in all_records if r.time >= l_start and r.time <= l_end]
        
        new_lap = Lap(
            start_time=l_start,
            trackpoints=lap_tps,
            total_time_seconds=lap_data['total_time'],
            distance_meters=lap_data['distance'],
            calories=lap_data['calories'],
            reps=lap_data['reps']
        )
        final_laps.append(new_lap)
        
    activity = Activity(
        start_time=start_time,
        laps=final_laps,
        sport=sport
    )
    
    return activity
