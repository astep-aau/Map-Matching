# tests/test_repositories.py
import pytest
from map_matching.repositories.node_repository import NodeRepository
from map_matching.repositories.road_segment_repository import RoadSegmentRepository
from map_matching.repositories.trip_repository import TripRepository
from map_matching.repositories.matched_trip_repository import MatchedTripRepository


REPOSITORY_CLASSES = [
   NodeRepository,
   TripRepository,
   RoadSegmentRepository,
   MatchedTripRepository,
]


@pytest.mark.parametrize(
   "repository_class",
   REPOSITORY_CLASSES,
   ids=lambda cls: cls.__name__,
)
def test_repository(db_connection, repository_class):
   repository = repository_class(db_connection)
   try:
      # test_repository() returns a string in the CLI; keep behavior identical
      result = repository.test_repository()
      assert result is not None and result != ""
   except Exception:
      db_connection.rollback()
      raise