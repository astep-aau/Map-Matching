import os
import shutil

from fmm import Network, NetworkGraph, UBODT, UBODTGenAlgorithm

from map_matching.repositories.road_segment_repository import RoadSegmentRepository


NETWORK_CRS = {"beijing": 32650, "porto": 32629}


def export_network(road_segments: RoadSegmentRepository) -> str:
    source = road_segments.source
    crs = NETWORK_CRS[source]
    folder = f"/data/{source}_edges_{crs}"
    file = f"{folder}/edges.shp"
    # If the file already exists in the cache, then return it
    if os.path.exists(file):
        return file

    # Use a temporary folder and delete any old one left from a failed export
    temporary = f"{folder}_tmp"
    shutil.rmtree(temporary, ignore_errors=True)

    print(f"Exporting {source} roads to {file}")
    road_segments.export_to_shapefile(temporary, crs)

    os.replace(temporary, folder)
    return file


def load_network(road_segments: RoadSegmentRepository) -> tuple[Network, NetworkGraph]:
    # Loads the roads from the file into memory, so FMM can use them. Also a grid for fast lookups
    network = Network(export_network(road_segments), "id", "source", "target")

    # Builds the road graph - which roads are connected and what way you can drive them
    graph = NetworkGraph(network)

    print(f"Network loaded: {network.get_node_count()} nodes, {network.get_edge_count()} edges")
    return network, graph


def load_ubodt(network: Network, graph: NetworkGraph, delta: float, source: str) -> UBODT:

    ubodt_file = f"/data/{source}_ubodt_{NETWORK_CRS[source]}_{int(delta)}.bin"

    if not os.path.exists(ubodt_file):
        print(f"Generating UBODT (delta={delta} m) Might be slow")
        temporary = f"{ubodt_file}.tmp"
        UBODTGenAlgorithm(network, graph).generate_ubodt(temporary, delta, binary=True, use_omp=True)
        os.replace(temporary, ubodt_file)

    return UBODT.read_ubodt_binary(ubodt_file)