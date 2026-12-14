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


def test_node_repository_fetch_nodes(db_connection):
   with rollback_on_exception(db_connection):
      beijing_repository = NodeRepository(db_connection, "beijing")
      porto_repository = NodeRepository(db_connection, "porto")
      beijing_select_sql = beijing_repository.NODES_SQL[beijing_repository.source]
      porto_select_sql = porto_repository.NODES_SQL[porto_repository.source]

      beijing_first_row = beijing_repository.fetch(beijing_select_sql + " LIMIT 1")
      porto_first_row = porto_repository.fetch(porto_select_sql + " LIMIT 1")

      assert beijing_first_row is not None or ""
      assert porto_first_row is not None or ""


def test_trip_repository_get_batch(db_connection):
   with rollback_on_exception(db_connection):
      beijing_repository = TripRepository(db_connection, "beijing")
      porto_repository = TripRepository(db_connection, "porto")

      beijing_first_row = beijing_repository.get_batch("test", 0, 1)
      porto_first_row = porto_repository.get_porto_batch("test", 0, 1)

      assert beijing_first_row is not None or ""
      assert porto_first_row is not None or ""


def test_road_segment_repository_fetch_edges(db_connection):
   with rollback_on_exception(db_connection):
      beijing_repository = RoadSegmentRepository(db_connection, "beijing")
      porto_repository = RoadSegmentRepository(db_connection, "porto")
      beijing_select_sql = beijing_repository.EDGES_SQL[beijing_repository.source]
      porto_select_sql = porto_repository.EDGES_SQL[porto_repository.source]

      beijing_first_row = beijing_repository.fetch(beijing_select_sql + " LIMIT 1")
      porto_first_row = porto_repository.fetch(porto_select_sql + " LIMIT 1")

      assert beijing_first_row is not None or ""
      assert porto_first_row is not None or ""


def test_matched_trip_repository_insert(db_connection):
   with rollback_on_exception(db_connection):
      repository = MatchedTripRepository(db_connection)
      cursor = repository.connection.cursor()

      try:
         cursor.execute(
            repository.INSERT_SQL,
            ("repository_test", "0", "0", "fmm", "failed", None, Jsonb({}), None, None, repository.source, 0.0, 0.0, 0),
         )
      finally:
         cursor.close()
      first_row = repository.fetch("SELECT 1 FROM map_matching.matched_trajectories")

      assert first_row is not None or ""
