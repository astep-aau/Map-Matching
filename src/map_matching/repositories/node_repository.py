from map_matching.repositories.base_repository import BaseRepository

from map_matching.models.node import Node
from map_matching.models.coordinate import Coordinate 

class NodeRepository(BaseRepository):

    NODES_SQL ={
        "beijing" : "SELECT osmid, x, y FROM osm_nodes",
        "porto" : "SELECT node_id, ST_X(geometry), ST_Y(geometry) FROM diffmm_porto.nodes"
    }

    def get_all(self) -> tuple[Node,...]:
        rows = self.fetch(self.NODES_SQL[self.source])
        return tuple(self.convert_to_node(row) for row in rows)

    def convert_to_node(self, row: tuple) -> Node:
        return Node(
            id=row[0],
            coordinate=Coordinate(row[1], row[2])
        )

    def test_repository(self) -> str:
        sql = self.NODES_SQL[self.source]
        count = self.fetch(f"SELECT count(*) FROM ({sql}) AS nodes")[0][0]
        first = self.convert_to_node(self.fetch(f"{sql} LIMIT 1")[0])
        return f"Node Repository ({self.source}) has {count} rows, This is the first one: {first}"