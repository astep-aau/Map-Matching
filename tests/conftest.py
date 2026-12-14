import pytest
from pathlib import Path


def mark_tests_by_type(items):
   """Scans each test in "tests/" and assigns it a marker (e.g. "unit" or
   "integration") based on its top-level folder under "tests/". Tests
   outside "tests/" are left unmarked."""

   # folder name -> marker
   markers_by_folder = {
      "unit": pytest.mark.unit,
      "integration": pytest.mark.integration,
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