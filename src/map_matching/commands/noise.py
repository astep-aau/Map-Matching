import math
import random

from map_matching.models.coordinate import Coordinate
from map_matching.models.gps_point import GpsPoint
from map_matching.models.trip import Trip
from map_matching.models.trip_id import TripId


def add_noise(trip: Trip, noise_m: int, seed: int) -> Trip:
    """Return a noisy copy of the trip, with dataset suffixed by _noise<N>."""
    rng = random.Random(f"{seed}:{trip.id.taxi_id}:{trip.id.trajectory_id}")
    noisy_points = []
    for point in trip.points:
        lat = point.coordinate.lat
        dlat = rng.gauss(0.0, noise_m) / 111320
        dlon = rng.gauss(0.0, noise_m) / (111320 * math.cos(math.radians(lat)))
        noisy_points.append(
            GpsPoint(
                coordinate=Coordinate(lon=point.coordinate.lon + dlon, lat=lat + dlat),
                timestamp=point.timestamp,
            )
        )
    return Trip(
        id=TripId(
            dataset=f"{trip.id.dataset}_noise{noise_m}",
            taxi_id=trip.id.taxi_id,
            trajectory_id=trip.id.trajectory_id,
        ),
        points=tuple(noisy_points),
    )
