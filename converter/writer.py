from lxml import etree
from pathlib import Path
from .models import Activity, TrackPoint

NS_TCX_V2 = "http://www.garmin.com/xmlschemas/TrainingCenterDatabase/v2"
NS_MAP = {None: NS_TCX_V2} # Default namespace

def format_datetime(dt):
    # TCX expects Z at the end for UTC, or offset. 
    # Assuming dt is naive or UTC for now, appending Z.
    return dt.strftime("%Y-%m-%dT%H:%M:%S.000Z")

def write_tcx_file(activity: Activity, output_path: Path):
    # E = Element factory with namespace
    def E(tag, *children, **attribs):
        elem = etree.Element(f"{{{NS_TCX_V2}}}{tag}", **attribs)
        for child in children:
            if isinstance(child, (str, float, int)):
                elem.text = str(child)
            elif etree.iselement(child):
                elem.append(child)
        return elem

    root = E("TrainingCenterDatabase")
    
    activities_elem = E("Activities")
    root.append(activities_elem)
    
    activity_elem = E("Activity", Sport=activity.sport)
    activities_elem.append(activity_elem)
    
    # ID is usually the start time
    rec_id = format_datetime(activity.start_time)
    activity_elem.append(E("Id", rec_id))
    
    # Simple case: 1 Lap containing all trackpoints
    lap_elem = E("Lap", StartTime=rec_id)
    activity_elem.append(lap_elem)
    
    # TotalTimeSeconds, DistanceMeters are required in Lap usually, 
    # but we will minimally populate for now or calculate from trackpoints
    # For robust TCX, we should probably calculate strict totals.
    # Let's check last-first for time/distance
    total_time = 0.0
    total_dist = 0.0
    if activity.trackpoints:
        total_time = (activity.trackpoints[-1].time - activity.trackpoints[0].time).total_seconds()
        if activity.trackpoints[-1].distance_meters:
            total_dist = activity.trackpoints[-1].distance_meters

    lap_elem.append(E("TotalTimeSeconds", str(total_time)))
    lap_elem.append(E("DistanceMeters", str(total_dist)))
    
    # We can omit Calorries/Intensity etc if unknown, sometimes 0 is safer
    lap_elem.append(E("Calories", "0")) 
    lap_elem.append(E("Intensity", "Active"))
    lap_elem.append(E("TriggerMethod", "Manual"))
    
    track_elem = E("Track")
    lap_elem.append(track_elem)
    
    for tp in activity.trackpoints:
        tp_elem = E("Trackpoint")
        tp_elem.append(E("Time", format_datetime(tp.time)))
        
        if tp.latitude is not None and tp.longitude is not None:
            pos_elem = E("Position")
            pos_elem.append(E("LatitudeDegrees", str(tp.latitude)))
            pos_elem.append(E("LongitudeDegrees", str(tp.longitude)))
            tp_elem.append(pos_elem)
            
        if tp.altitude_meters is not None:
            tp_elem.append(E("AltitudeMeters", str(tp.altitude_meters)))
            
        if tp.distance_meters is not None:
            tp_elem.append(E("DistanceMeters", str(tp.distance_meters)))
            
        if tp.heart_rate is not None:
            hr_elem = E("HeartRateBpm")
            hr_elem.append(E("Value", str(tp.heart_rate)))
            tp_elem.append(hr_elem)
            
        if tp.cadence is not None:
            tp_elem.append(E("Cadence", str(tp.cadence)))

        track_elem.append(tp_elem)
        
    tree = etree.ElementTree(root)
    
    # Write to file with pretty print
    with open(output_path, "wb") as f:
        tree.write(f, pretty_print=True, xml_declaration=True, encoding="UTF-8")
