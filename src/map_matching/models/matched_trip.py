from dataclasses import dataclass, field
from typing import Literal

from map_matching.models.trip_id import TripId


@dataclass(frozen=True, slots=True)
class MatchedTrip:
    trip_id: TripId                               
    algorithm: Literal["fmm", "stmatch"]
    status: Literal["matched", "failed"]
    road_points: tuple[int, ...] = ()             
    params: dict = field(default_factory=dict)
    origin_node_id: int | None = None
    destination_node_id: int | None = None
    execution_time_ms: float = 0.0
    # Run-level cost (e.g. UBODT load), set on the first trip of a run only, as MapMatchBench sums it
    preprocessing_time_ms: float = 0.0
    observation_count: int = 0