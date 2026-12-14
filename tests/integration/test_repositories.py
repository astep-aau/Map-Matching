import pytest
import contextlib
from psycopg.types.json import Jsonb

from map_matching.repositories.node_repository import NodeRepository
from map_matching.repositories.road_segment_repository import RoadSegmentRepository
from map_matching.repositories.trip_repository import TripRepository
from map_matching.repositories.matched_trip_repository import MatchedTripRepository

@contextlib.contextmanager # This allows us to use the function with the "with" keyword. When run with "with", everything before "yield" is called, then the code block beneath "with" is called, then lastly everything below "yield" is called.
def rollback_on_exception(db_connection):
    """Roll back the shared connection if the block raises."""
    try:
        yield 
    except Exception:
        db_connection.rollback()
        raise


def test_node_repository_count_and_first(db_connection):
   with rollback_on_exception(db_connection):
      repository = NodeRepository(db_connection)
            
      sql = repository.NODES_SQL[repository.source]
      count = repository.fetch(f"SELECT count(*) FROM ({sql}) AS nodes")[0][0]
      first = repository.convert_to_node(repository.fetch(f"{sql} LIMIT 1")[0])
   
      assert count >= 1
      assert first is not None


def test_trip_repository_count_and_first_beijing(db_connection):
   with rollback_on_exception(db_connection):
      beijing_repository = TripRepository(db_connection, "beijing")

      count = beijing_repository.fetch("SELECT count(*) FROM trajectories")[0][0]
      first = beijing_repository.convert_to_trip(beijing_repository.fetch("SELECT dataset, taxi_id, trajectory_id, gps_points FROM trajectories LIMIT 1")[0])

      assert count >= 1
      assert first is not None


def test_trip_repository_count_and_first_porto(db_connection):
   with rollback_on_exception(db_connection):
      porto_repository = TripRepository(db_connection, "porto")

      count = porto_repository.fetch("SELECT count(DISTINCT (split, trip_id)) FROM diffmm_porto.gps_points")[0][0]
      first = porto_repository.get_porto_batch("test", 0, 1)[0]

      assert count >= 1
      assert first is not None


def test_road_segment_repository_count_and_first(db_connection):
   with rollback_on_exception(db_connection):
      repository = RoadSegmentRepository(db_connection)

      sql = repository.EDGES_SQL[repository.source]
      count = repository.fetch(f"SELECT count(*) FROM ({sql}) AS edges")[0][0]
      first = repository.convert_to_road_segment(repository.fetch(f"{sql} LIMIT 1")[0])

      assert count >= 1
      assert first is not None


def test_matched_trip_repository_insert(db_connection):
   with rollback_on_exception(db_connection):
      repository = MatchedTripRepository(db_connection)
      cursor = repository.connection.cursor()

      # Insert a row, because the matched trip table could be empty if the map matching tool has not yet been run once
      try:
         cursor.execute(
            repository.INSERT_SQL,
            ("repository_test", "0", "0", "fmm", "failed", None, Jsonb({}), None, None, repository.source, 0.0, 0.0, 0),
         )
      finally:
         cursor.close()
      count = repository.fetch("SELECT count(*) FROM map_matching.matched_trajectories")[0][0]

      assert count >= 1
