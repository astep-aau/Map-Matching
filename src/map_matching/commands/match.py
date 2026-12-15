from dataclasses import replace
from time import perf_counter
from enum import Enum
from typing import Annotated

import typer

from map_matching.repositories.config import Settings
from map_matching.repositories.connection import connect
from map_matching.repositories.trip_repository import TripRepository
from map_matching.repositories.road_segment_repository import RoadSegmentRepository

from map_matching.algorithms.fmm.fmm_matcher import FMMMatcher
from map_matching.algorithms.stmatch.st_matcher import STMatcher
from map_matching.repositories.matched_trip_repository import MatchedTripRepository
from map_matching.algorithms.network import load_network, load_ubodt, NETWORK_CRS
from map_matching.algorithms.native_output import silence_native_output
from map_matching.commands.progress import MatchProgress
from map_matching.commands._noise import add_noise


class Algorithm(str, Enum):
    fmm = "fmm"
    stmatch = "stmatch"


class Source(str, Enum):
    beijing = "beijing"
    porto = "porto"


def match(
        algorithm: Annotated[Algorithm, typer.Option(help="Which algorithm to use.")] = Algorithm.fmm,
        dataset: Annotated[str, typer.Option(help="Dataset to match. Beijing: traj_valid, traj_test. Porto: train, valid, test.")] = None,
        limit: Annotated[int | None, typer.Option(help="Maximum number of trips to match. Default: all")] = None,
        batch_size: Annotated[int, typer.Option(help="Trips fetched per batch.")] = 500,
        k: Annotated[int, typer.Option(help="Number of candidate roads per GPS point.")] = 8,
        radius: Annotated[float, typer.Option(help= "Candidate search radius, in metres.")] = 300.0,
        gps_error: Annotated[float, typer.Option(help="Expected GPS error, in metres.")] = 50.0,
        delta: Annotated[float, typer.Option(help="Delta value given to Ubodt.")] = 3000.0,
        vmax: Annotated[float, typer.Option(help="Maximum speed of the vehicle, in metres per second.")] = 30.0,
        factor: Annotated[float, typer.Option(help="Factor for the STmatch algorithm.")] = 1.5,
        dry_run: Annotated[bool, typer.Option(help="Match but do not save results.")] = False,
        source: Annotated[Source, typer.Option(help="Which data source to use")] = Source.beijing,
        noise: Annotated[int, typer.Option(min=0, help="Gaussian GPS noise added to each point, standard deviation in metres. 0 = none. Results are saved as <dataset>_noise<N>.")] = 0,
        seed: Annotated[int, typer.Option(help="Seed for the GPS noise.")] = 42,
) -> None:
    """This command executes map matching to trips from the database with the chosen algorithm."""
    #this functionality should be exported to its own command potentially
    
    settings = Settings.load_env_info()
    source_name = source.value
    if dataset is None:
        dataset = "valid" if source == Source.porto else "traj_valid"
    if source == Source.porto:
        dataset = dataset.removeprefix("porto_")
    crs = NETWORK_CRS[source.name]

    #create database connection
    connection = connect(settings)

    #try fetching trajectories
    try:
        done = 0
        batch_number = 0
        total_matched = 0
        total_failed = 0

        trip_fetcher = TripRepository(connection, source_name)
        road_segment_fetcher = RoadSegmentRepository(connection, source_name)
        matched_trip_uploader = MatchedTripRepository(connection, source_name)

        # Loading and matching print FMM/spdlog diagnostics and plain prints;
        # keep all of it out of the way so only the [match] batch lines remain.
        with silence_native_output():
            network, graph = load_network(road_segment_fetcher)
            edge_endpoints = road_segment_fetcher.get_endpoints()

            #instantiate either fmm matcher or stmatcher, with all their parameters, depending on which algorithm user selected
            #the shared network load above is not counted as preprocessing, only the algorithm's own setup
            preprocessing_start = perf_counter()
            if algorithm == Algorithm.stmatch:
                params = {"k": k, "radius": radius, "gps_error": gps_error, "vmax": vmax, "factor": factor}
                matcher = STMatcher(network, graph, params, edge_endpoints, crs)
            else: 
                params = {"k": k, "radius": radius, "gps_error": gps_error, "delta": delta} 
                ubodt = load_ubodt(network, graph, delta, source_name)
                matcher = FMMMatcher(network, graph, ubodt, params, edge_endpoints, crs)
            if noise > 0:
                params["noise"] = noise
                params["seed"] = seed
            preprocessing_time_ms = (perf_counter() - preprocessing_start) * 1000

        progress = MatchProgress()
        progress.start(limit)
        while True:
            batch = trip_fetcher.get_batch(dataset=dataset, batch_number = batch_number, batch_size= batch_size)
            
            if limit is not None:
                batch = batch[:limit - done]
            
            if not batch:
                break
            if noise > 0:
                batch = [add_noise(trip, noise, seed) for trip in batch]
            with silence_native_output():
                results = [matcher.match_trip(trip) for trip in batch]
            if batch_number == 0:
                results[0] = replace(results[0], preprocessing_time_ms = preprocessing_time_ms)
            
            if not dry_run:
                matched_trip_uploader.save_all(results)
            failed = sum(1 for r in results if r.status == "failed")
            total_failed += failed
            total_matched += len(results) - failed
            
            done += len(batch)
            batch_number += 1
            progress.batch(
                batch_number, len(batch), len(results) - failed, failed,
                done, total_matched, total_failed,
            )

    finally:
        connection.close()