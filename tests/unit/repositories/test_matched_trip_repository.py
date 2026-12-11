import pytest
from psycopg.types.json import Jsonb
from typing import Literal
from map_matching.models.matched_trip import MatchedTrip
from map_matching.models.trip_id import TripId
from map_matching.repositories.matched_trip_repository import MatchedTripRepository

@pytest.fixture
def mocked_connection(mocker):
   return mocker.MagicMock()

@pytest.fixture
def mocked_repository(mocked_connection):
   return MatchedTripRepository(mocked_connection, source="beijing")

def mock_trip(status: Literal["matched", "failed"], road_points=(1, 2, 3), **kwargs): # **kwargs collects any extra keyword arguments, which allows callers to add additional information to the mocked trip.
   return MatchedTrip(
      trip_id=TripId(dataset="d", taxi_id="t", trajectory_id="0"),
      algorithm="fmm",
      status=status,
      road_points=road_points,
      params={"k": 1},
      origin_node_id=10,
      destination_node_id=20,
      execution_time_ms=1.5,
      preprocessing_time_ms=0.5,
      observation_count=3,
      **kwargs,
   )

class TestConvertToRow:
   def test_matched_trip_serializes_road_points(self, mocked_repository):
      row = mocked_repository.convert_to_row(mock_trip(status="matched", road_points=(1, 2, 3)))

      assert row[4] == "matched" # this row corresponds to MatchedTrip.status
      assert isinstance(row[5], Jsonb) # this row corresponds a Jsonb object, which wraps the road points into a list
      assert row[5].obj == [1, 2, 3]
      assert isinstance(row[6], Jsonb) # this row corresponds a Jsonb object, which wraps the trip parameters

   def test_non_matched_trip_nulls_road_points(self, mocked_repository):
      row = mocked_repository.convert_to_row(mock_trip(status="failed"))

      assert row[5] is None # this row corresponds a Jsonb object, which wraps the road points into a list
      assert row[4] == "failed" # this row corresponds to MatchedTrip.status

   def test_row_shape_matches_insert_columns(self, mocked_repository):
      row = mocked_repository.convert_to_row(mock_trip(status="matched"))

      assert len(row) == 13
      assert mocked_repository.INSERT_SQL.count("%s") == 13

   def test_source_is_injected_from_repository(self, mocked_repository):
      row = mocked_repository.convert_to_row(mock_trip(status="matched"))
      
      assert row[9] == "beijing"

class TestSaveAll:
   def test_commits_and_closes_on_success(self, mocked_repository, mocked_connection):
      cursor = mocked_connection.cursor.return_value
      trips = (mock_trip(status="matched"), mock_trip(status="failed"))

      mocked_repository.save_all(trips)

      cursor.executemany.assert_called_once()
      call_rows = cursor.executemany.call_args.args[1]
      assert len(call_rows) == 2
      mocked_connection.commit.assert_called_once()
      mocked_connection.rollback.assert_not_called()
      cursor.close.assert_called_once()

   def test_rolls_back_and_closes_on_failure(self, mocked_repository, mocked_connection):
      cursor = mocked_connection.cursor.return_value
      cursor.executemany.side_effect = RuntimeError("test") # Makes calling cursor.executemany throw an error 

      with pytest.raises(RuntimeError, match="test"):
         mocked_repository.save_all((mock_trip(status="matched"),))

      mocked_connection.rollback.assert_called_once()
      mocked_connection.commit.assert_not_called()
      cursor.close.assert_called_once()

   def test_empty_batch_still_commits(self, mocked_repository):
      mocked_repository.save_all(())
      mocked_repository.connection.commit.assert_called_once()