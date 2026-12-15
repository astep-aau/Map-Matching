import math

from map_matching.commands._noise import add_noise
from map_matching.models.coordinate import Coordinate
from map_matching.models.gps_point import GpsPoint
from map_matching.models.trip import Trip
from map_matching.models.trip_id import TripId


def make_trip(dataset="porto_valid", count=1):
    point = GpsPoint(coordinate=Coordinate(lon=-8.6109, lat=41.1496), timestamp=1000.0)
    return Trip(id=TripId(dataset=dataset, taxi_id="taxi1", trajectory_id="traj1"), points=(point,) * count)


def test_add_noise_is_deterministic_and_keeps_ids():
    trip = make_trip(count=5)

    first = add_noise(trip, 30, 42)
    second = add_noise(trip, 30, 42)

    assert first == second
    assert first.id.dataset == "porto_valid_noise30"
    assert first.id.taxi_id == trip.id.taxi_id
    assert first.id.trajectory_id == trip.id.trajectory_id
    assert [p.timestamp for p in first.points] == [p.timestamp for p in trip.points]


def test_add_noise_mean_displacement_matches_gaussian_sigma():
    sigma = 30
    trip = make_trip(count=2000)

    noisy = add_noise(trip, sigma, 42)

    lat0 = trip.points[0].coordinate.lat
    lon0 = trip.points[0].coordinate.lon
    displacements = []
    for p in noisy.points:
        dy = (p.coordinate.lat - lat0) * 111320
        dx = (p.coordinate.lon - lon0) * 111320 * math.cos(math.radians(lat0))
        displacements.append(math.hypot(dx, dy))
    mean = sum(displacements) / len(displacements)
    expected = sigma * math.sqrt(math.pi / 2)
    assert abs(mean - expected) / expected < 0.2


def test_noise_zero_leaves_points_unchanged():
    trip = make_trip(count=5)

    # match.py skips add_noise entirely when noise == 0, keeping the dataset name
    result = add_noise(trip, 0, 42)

    assert [p.coordinate for p in result.points] == [p.coordinate for p in trip.points]
    assert [p.timestamp for p in result.points] == [p.timestamp for p in trip.points]
