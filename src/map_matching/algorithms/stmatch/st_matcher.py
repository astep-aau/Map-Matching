from fmm import STMATCH, STMATCHConfig, Network, NetworkGraph, Trajectory, wkt2linestring

from map_matching.algorithms.base_matcher import trip_to_wkt, BaseMatcher
from map_matching.models.trip import Trip


class STMatcher(BaseMatcher):
    algorithm = "stmatch"

    def __init__(self, network: Network, graph: NetworkGraph, params: dict, edge_endpoints: dict, crs: int):
        super().__init__(params, edge_endpoints, crs)
        self.model = STMATCH(network, graph)
        self.config = STMATCHConfig(params["k"], params["radius"], params["gps_error"], params["vmax"], params["factor"])
     
    def find_edges(self, trip: Trip) -> list[int]:
        # The GPS points as a line in metres, and the time of each point
        line = wkt2linestring(trip_to_wkt(trip, self.to_metres))
        timestamps = [float(point.timestamp) for point in trip.points]

        # Return the most likely route between the GPS points
        result = self.model.match_traj(Trajectory(0, line, timestamps), self.config)
        return list(result.cpath)
