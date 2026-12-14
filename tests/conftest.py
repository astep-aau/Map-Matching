import pytest
from pathlib import Path

from map_matching.repositories.config import Settings
from map_matching.repositories.connection import connect


def mark_tests_by_type(items):
   """Scans each test in "tests/" and assigns it a marker (e.g. "unit" or "integration") based on its top-level folder under "tests/". Tests outside "tests/" are left unmarked."""

   # folder name -> marker
   markers_by_folder = {
      "unit": pytest.mark.unit,
      "integration": pytest.mark.integration,
      "end_to_end": pytest.mark.end_to_end
   }

   tests_root = Path(__file__).parent.resolve()
   for item in items:
      # path relative to "tests/" (for example, "unit/test_foo.py")
      try:
         rel = Path(item.fspath).resolve().relative_to(tests_root)
      except ValueError:
         continue # item is not under "tests/", so leave it unmarked

      marker = markers_by_folder.get(rel.parts[0])
      if marker is not None:
         item.add_marker(marker)


def pytest_collection_modifyitems(items):
   mark_tests_by_type(items)


# scope="session" runs the fixture once per pytest run. So, the fixture is shared by every test in the run. This saves us from connecting to the database for every integration test, which could become computationally expensive with many tests.
@pytest.fixture(scope="session")
def db_connection_without_rollback():
   """WARNING: Does not roll back changes after each test."""

   connection = connect(Settings.load_env_info())

   # Prevent others from closing the database connection by storing a pointer to the real close function and overwriting the connection's pointer to the close function with an empty function
   real_close_function = connection.close
   connection.close = lambda: None

   try:
      yield connection
   finally:
      real_close_function() # Use the stored real close function


@pytest.fixture
def db_connection(db_connection_without_rollback):
   """Rolls back changes after each test."""

   try:
      yield db_connection_without_rollback
   finally:
      db_connection_without_rollback.rollback()