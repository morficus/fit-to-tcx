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
class Activity:
    start_time: datetime
    trackpoints: List[TrackPoint] = field(default_factory=list)
    sport: str = "Biking"  # Default to Biking, can be inferred
    id: Optional[str] = None # Generally the start time formatted
