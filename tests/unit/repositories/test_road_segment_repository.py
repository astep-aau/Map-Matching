import pytest
from map_matching.repositories.road_segment_repository import RoadSegmentRepository

@pytest.fixture
def mocked_repository(mocker):
   return RoadSegmentRepository(mocker.MagicMock())

class TestConvertCoords:
   def test_parses_simple_linestring(self, mocked_repository):
      coords = mocked_repository.convert_coords("LINESTRING(1.0 2.0, 3.0 4.0, 5.0 6.0)")
      assert [(c.lon, c.lat) for c in coords] == [(1.0, 2.0), (3.0, 4.0), (5.0, 6.0)]

   def test_handles_leading_and_trailing_whitespace(self, mocked_repository):
      coords = mocked_repository.convert_coords("LINESTRING( 1.5 2.5 , 3.5 4.5 )")
      assert len(coords) == 2

   def test_handles_extra_decimal_precision(self, mocked_repository):
      coords = mocked_repository.convert_coords("LINESTRING(116.3974280 39.9092300, 116.3980000 39.9100000)")
      assert coords[0].lon == pytest.approx(116.3974280)

class TestGetEndpoints:
   def test_get_endpoints_builds_dict(self, mocker, mocked_repository):
      mocked_repository.fetch = mocker.MagicMock(return_value=[(1, 10, 20), (2, 20, 30)])
      assert mocked_repository.get_endpoints() == {1: (10, 20), 2: (20, 30)}

class TestExportToShapefile:
   def test_export_sets_password_and_checks_exit(self, mocker, mocked_repository):
      mocked_repository.connection.info.host = "h"
      mocked_repository.connection.info.port = "5432"
      mocked_repository.connection.info.dbname = "d"
      mocked_repository.connection.info.user = "u"
      mocked_repository.connection.info.password = "pw"
      mocked_subprocess_run = mocker.patch("map_matching.repositories.road_segment_repository.subprocess.run")

      mocked_repository.export_to_shapefile("/tmp/out", crs=32650)

      args, kwargs = mocked_subprocess_run.call_args
      assert args[0][0] == "ogr2ogr"
      assert kwargs["check"] is True
      assert kwargs["env"]["PGPASSWORD"] == "pw"
      assert "SRID=32650" not in args[0][-1]  # careful: current code uses format() not ST_Transform literal