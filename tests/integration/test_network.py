# tests/test_network.py
import pytest
from map_matching.algorithms.network import load_network
from map_matching.repositories.road_segment_repository import RoadSegmentRepository

def test_network_loads_all_edges(db_connection):
   network, graph = load_network(RoadSegmentRepository(db_connection))

   with db_connection.cursor() as cursor:
      cursor.execute("SELECT count(*) FROM osm_edges")
      expected = cursor.fetchone()[0]

   loaded = network.get_edge_count()
   assert loaded == expected, (
      f"osm_edges has {expected} edges, but FMM loaded {loaded}"
   )