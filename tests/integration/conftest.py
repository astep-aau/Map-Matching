import pytest
from map_matching.repositories.config import Settings
from map_matching.repositories.connection import connect


# scope="session" runs the fixture once per pytest run. So, the fixture is shared by every test in the run.
@pytest.fixture(scope="session")
def db_connection():
   """Session-scoped database connection shared across integration tests."""
   connection = connect(Settings.load_env_info())
   try:
      yield connection
   finally:
      connection.close()