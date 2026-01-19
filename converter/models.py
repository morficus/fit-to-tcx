from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional

@dataclass
class TrackPoint:
    time: datetime
    latitude: Optional[float] = None  # Degrees
    longitude: Optional[float] = None  # Degrees
    altitude_meters: Optional[float] = None
    distance_meters: Optional[float] = None
    heart_rate: Optional[int] = None
    cadence: Optional[int] = None
    speed_mps: Optional[float] = None  # Meters per second
    power_watts: Optional[int] = None

@dataclass
class Lap:
    start_time: datetime
    trackpoints: List[TrackPoint] = field(default_factory=list)
    total_time_seconds: float = 0.0
    distance_meters: float = 0.0
    calories: Optional[int] = None
    intensity: str = "Active"
    trigger_method: str = "Manual"
    reps: Optional[int] = None  # From total_cycles
    
@dataclass
class Activity:
    start_time: datetime
    laps: List[Lap] = field(default_factory=list)
    sport: str = "Other" 
    id: Optional[str] = None # Generally the start time formatted
