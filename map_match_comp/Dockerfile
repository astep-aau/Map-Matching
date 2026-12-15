# ---------------------------------------------------------------
# Image for the MapMatchBench comparison script (compare_db.py)
#
#   docker build -t astep/map-match-comp map_match_comp
#   docker run --rm astep/map-match-comp --help
#
# Trixie (GCC 14) is required: the C++ code uses <format> and <expected>.
# ---------------------------------------------------------------

# ---------- Stage 1: build the pybind11 module ----------
FROM python:3.12-slim-trixie AS build

RUN apt-get update && apt-get install -y --no-install-recommends g++ \
    && rm -rf /var/lib/apt/lists/* \
    && pip install --no-cache-dir pybind11

WORKDIR /app
COPY bindings.cpp map_match_bench.cpp map_match_bench.hpp ./
RUN g++ -O3 -Wall -shared -std=c++23 -fPIC -DPYTHON_MODULE \
        $(python -m pybind11 --includes) \
        bindings.cpp map_match_bench.cpp \
        -o mapmatchbench$(python -c 'import sysconfig; print(sysconfig.get_config_var("EXT_SUFFIX"))')

# ---------- Stage 2: the map-match-comp image ----------
FROM python:3.12-slim-trixie

# Logs are printed immediately (important for `kubectl logs`),
# no pip cache / version check keeps the image small and the build quiet.
ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# psycopg[binary] ships its own libpq, so no extra apt packages are needed here.
RUN pip install 'psycopg[binary]>=3.2'

WORKDIR /app
COPY --from=build /app /app
COPY compare_db.py ./

# Fail the build early if the compiled module can't be imported
RUN python -c "import mapmatchbench"

# Do not run as root inside the container
RUN useradd --create-home --uid 1000 mapmatch
USER mapmatch

ENTRYPOINT ["python", "compare_db.py"]
