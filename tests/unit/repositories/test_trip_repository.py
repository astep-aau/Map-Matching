import pytest
from map_matching.repositories.trip_repository import TripRepository

# In programming, "dispatch" means selecting and routing execution to the right piece of code. In this test's case, we want to check that Beijing and Porto are handled differently.
class TestGetBatchDispatch:
   def test_beijing_is_default(self, mocker):
      mocked_repository = TripRepository(mocker.MagicMock())
      mocked_repository.fetch = mocker.MagicMock(return_value=[]) # Overwrites the "fetch", which "mocked_repository.get_batch" uses
      mocked_repository.get_porto_batch = mocker.MagicMock() # Overwrites the "get_porto_batch"

      mocked_repository.get_batch("test", batch_number=1, batch_size=5)

      mocked_repository.get_porto_batch.assert_not_called()
      mocked_repository.fetch.assert_called_once()

   def test_porto_delegates(self, mocker):
      mocked_repository = TripRepository(mocker.MagicMock(), source="porto")
      mocked_repository.fetch = mocker.MagicMock() # Overwrites the "fetch", which "mocked_repository.get_porto_batch" uses
      mocked_repository.get_porto_batch = mocker.MagicMock(return_value=("porto",)) # Overwrites the "get_porto_batch"

      result = mocked_repository.get_batch("test", batch_number=1, batch_size=5)

      mocked_repository.get_porto_batch.assert_called_once()
      assert result == ("porto",)

class TestGetPortoBatch:
   def test_groups_points_by_trip_id(self, mocker):
      mocked_repository = TripRepository(mocker.MagicMock(), source="porto")
      # rows: (trip_id, lon, lat, timestamp)
      mocked_repository.fetch = mocker.MagicMock(return_value=[
         (7, 1.0, 2.0, 100.0),
         (7, 1.1, 2.1, 101.0),
         (8, 3.0, 4.0, 200.0),
      ])

      trips = mocked_repository.get_porto_batch("test", batch_number=0, batch_size=2)

      assert len(trips) == 2
      trip7, trip8 = trips
      assert trip7.id.trajectory_id == "7"
      assert trip7.id.dataset == "porto_test"
      assert trip7.id.taxi_id == "0"
      assert len(trip7.points) == 2
      assert trip8.id.trajectory_id == "8"
      assert len(trip8.points) == 1

   def test_batch_bounds_are_used_as_trip_id_range(self, mocker):
      mocked_repository = TripRepository(mocker.MagicMock(), source="porto")
      mocked_repository.fetch = mocker.MagicMock(return_value=[])

      mocked_repository.get_porto_batch("test", batch_number=3, batch_size=100)

      _, params = mocked_repository.fetch.call_args.args # Gets the arguments that were passed into the most recent call of the "fetch" function
      assert params == ("test", 300, 400)

class TestConerToGpsPoint:
   def test_convert_to_gps_point_maps_lon_lat_timestamp(self, mocker):
      mocked_repository = TripRepository(mocker.MagicMock())

      point = mocked_repository.convert_to_gps_point(("id", 123.0, 1.0, 2.0))

      assert point.coordinate.lon == 1.0
      assert point.coordinate.lat == 2.0
      assert point.timestamp == 123.0