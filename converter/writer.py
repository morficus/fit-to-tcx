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
    
    for lap in activity.laps:
        lap_start_str = format_datetime(lap.start_time)
        lap_elem = E("Lap", StartTime=lap_start_str)
        activity_elem.append(lap_elem)
        
        lap_elem.append(E("TotalTimeSeconds", str(lap.total_time_seconds)))
        lap_elem.append(E("DistanceMeters", str(lap.distance_meters)))
        
        if lap.calories is not None:
             lap_elem.append(E("Calories", str(lap.calories)))
        else:
             lap_elem.append(E("Calories", "0"))
             
        lap_elem.append(E("Intensity", lap.intensity))
        lap_elem.append(E("TriggerMethod", lap.trigger_method))
        
        # Add Notes if Reps are present (Unofficial standard, but common)
        if lap.reps is not None:
            lap_elem.append(E("Notes", f"Reps: {lap.reps}"))
        
        track_elem = E("Track")
        lap_elem.append(track_elem)
        
        for tp in lap.trackpoints:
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
