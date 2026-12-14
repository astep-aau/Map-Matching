import pytest
from map_matching.repositories.config import Settings
from map_matching.repositories.connection import connect


# scope="session" runs the fixture once per pytest run. So, the fixture is shared by every test in the run. This saves us from connecting to the database for every integration test, which could become computationally expensive with many tests.
@pytest.fixture(scope="session")
def db_connection_without_rollback():
   """WARNING: Does not roll back changes after each test."""
   connection = connect(Settings.load_env_info())
   try:
      yield connection
   finally:
      connection.close()


@pytest.fixture
def db_connection(db_connection_without_rollback):
   """Rolls back changes after each test."""
   try:
      yield db_connection_without_rollback
   finally:
      db_connection_without_rollback.rollback()