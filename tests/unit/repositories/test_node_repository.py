import pytest
from map_matching.repositories.node_repository import NodeRepository

class TestConverToNode:
   def test_convert_to_node(self, mocker):
      mocked_repository = NodeRepository(mocker.MagicMock())

      node = mocked_repository.convert_to_node((42, 1.5, 2.5))

      assert node.id == 42
      assert (node.coordinate.lon, node.coordinate.lat) == (1.5, 2.5)

class TestGetAll:
   @pytest.mark.parametrize("source, expected_table", [ ("beijing", "osm_nodes"), ("porto", "diffmm_porto.nodes"), ]) # Runs the test multiple times with different parameters
   def test_get_all_picks_source_query(self, mocker, source, expected_table):
      mocked_repository = NodeRepository(mocker.MagicMock(), source=source)
      mocked_repository.fetch = mocker.MagicMock(return_value=[])

      mocked_repository.get_all()
      
      assert expected_table in mocked_repository.fetch.call_args.args[0]