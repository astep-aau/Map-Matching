# aSTEP Map Matching!

Matches GPS trajectories from the database to the road network.

## Setup

1. Make sure that the database is running in a Docker container. The database lives in the ["Database" repository](https://github.com/astep-aau/Database). Set it up first and wait until `get-data` prints `Done`.

```bash
# In the "Database" repository, check whether the Docker container is running:
docker compose up -d db
```

2. Ready the .env file by creating a copy of the file ".env.example" and renaming it to ".env":

```bash
# In the "Map-Matching" repository, create a copy of the file ".env.example" and rename it to ".env":
cp .env.example .env
```

## How to use the map-matching service

1. Make sure that the map-matching service is running in a Docker container.

```bash
# Build the Docker container, if it is not already built:
docker compose up --build map-matching

# Check whether the Docker container is running:
docker compose up -d map-matching
```

2. You can now run commands. These are listed in the CLI when you build the Docker container.

```bash
# Run any command:
docker compose run --rm map-matching <command>

# Example of running the command "match" with the fmm algorithm and a couple of optional arguments:
docker compose run --rm map-matching match --algorithm fmm --dataset traj_valid --limit 5
```

## How to run tests

Units tests are automatically run when pushing or making pull request to the "main" branch via GitHub Actions (see the ".github/workflows/unit-tests.yml" file). In the future, it would be good to also implement automatic running of integration tests and end-to-end tests.

You can also manually run tests by using the following commands:

```bash
# Manually run all tests
docker compose run --rm map-matching-test -p no:cacheprovider tests/
```

```bash
# Manually run all unit tests
docker compose run --rm map-matching-test -m unit -p no:cacheprovider tests/
```

```bash
# Manually run all integration tests 
docker compose run --rm map-matching-test -m integration -p no:cacheprovider tests/
```

```bash
# Manually run all end-to-end tests 
docker compose run --rm map-matching-test -m end_to_end -p no:cacheprovider tests/
```

## Common issues

### Password authentication failed

If you get the error message `password authentication failed for user "postgres"`, it means that you have PostgreSQL installed on your machine, and it is using port 5432. You have 2 options to fix the error:
- Set `POSTGRES\_PORT=5433` in the data repo's `.env`, run `docker compose up -d db` there, and set `DOCKER\_DB\_PORT=5433` in this repo's `.env`.
- Stop the PostgreSQL service that is fighting with Docker over port 5432. On Windows, this can be done by hitting "WIN + R", then typing "services.msc", then right clicking the service "postgresql-x64-18" and pressing "stop". If you wish to not have to do this every time you restart your PC, you can disable the service from automatically starting by right-clicking it, then clicking "Properties", and then changing the "Startup type" from "Automatic" to "Manual".

