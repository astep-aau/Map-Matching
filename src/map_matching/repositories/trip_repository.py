from map_matching.repositories.base_repository import BaseRepository

from map_matching.models.trip import Trip
from map_matching.models.trip_id import TripId
from map_matching.models.coordinate import Coordinate
from map_matching.models.gps_point import GpsPoint

class TripRepository(BaseRepository):



    def count_trips(self) -> int:
        rows = self.fetch("SELECT count(*) FROM trajectories")
        return rows[0][0]

    def get_batch(self, dataset: str, batch_number: int, batch_size: int) -> tuple[Trip, ...]:
        if self.source == "porto":
            return self.get_porto_batch(dataset, batch_number, batch_size)
        rows = self.fetch("SELECT dataset, taxi_id, trajectory_id, gps_points FROM trajectories "
                          "WHERE dataset = %s "
                          "ORDER BY dataset, taxi_id, trajectory_id "
                          "LIMIT %s OFFSET %s",
                          (dataset, batch_size, batch_number * batch_size),
                          )
        return tuple(self.convert_to_trip(row) for row in rows)

    def get_porto_batch(self, split: str, batch_number: int, batch_size: int) -> tuple[Trip, ...]:
        first = batch_number * batch_size
        rows = self.fetch(
            "SELECT trip_id, longitude, latitude, extract(epoch FROM recorded_at)::float8 "
            "FROM diffmm_porto.gps_points "
            "WHERE split = %s AND trip_id > %s AND trip_id <= %s "
            "ORDER BY trip_id, point_no",
            (split, first, first + batch_size),
        )

        points_by_trip: dict[int, list[GpsPoint]] = {}
        for trip_id, lon, lat, timestamp in rows:
            points_by_trip.setdefault(trip_id, []).append(
                GpsPoint(coordinate=Coordinate(lon=lon, lat=lat), timestamp=timestamp)
            )
        return tuple(
            Trip(TripId(dataset=f"porto_{split}", taxi_id="0", trajectory_id=str(trip_id)), tuple(points))
            for trip_id, points in points_by_trip.items()
        )
    
    def get_all(self) -> tuple[Trip, ...]:
        rows = self.fetch("SELECT dataset, taxi_id, trajectory_id, gps_points FROM trajectories")
        return tuple(self.convert_to_trip(row) for row in rows)

    def convert_to_trip(self, row: tuple) -> Trip:
        return Trip(
            id = TripId(dataset=row[0], taxi_id=row[1], trajectory_id=row[2]),
            points = tuple(self.convert_to_gps_point(p) for p in row[3]),
        )

    def convert_to_gps_point(self, row: tuple) -> GpsPoint:
        return GpsPoint(
            coordinate = Coordinate(lon=row[2],lat=row[3]),
            timestamp = row[1],
        )

    def test_repository(self) -> str:
        if self.source == "porto":
            count = self.fetch("SELECT count(DISTINCT (split, trip_id)) FROM diffmm_porto.gps_points")[0][0]
            first = self.get_porto_batch("test", 0, 1)[0]
            return f"Trip Repository (porto) has {count} trips, this is the first one: {first}"
        count = self.fetch("SELECT count(*) FROM trajectories")[0][0]
        first = self.convert_to_trip(self.fetch("SELECT dataset, taxi_id, trajectory_id, gps_points FROM trajectories LIMIT 1")[0])
        return f"Trip Repository has {count} rows, this is the first one: {first}"