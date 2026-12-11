import pytest
from map_matching.repositories.base_repository import BaseRepository

@pytest.fixture
def mocked_connection(mocker): # "mocker" is another fixture
   return mocker.MagicMock() 

@pytest.fixture
def mocked_repository(mocked_connection):
   return BaseRepository(mocked_connection, source="beijing")

class TestFetch:
   def test_returns_all_rows_and_closes_cursor(self, mocked_repository, mocked_connection):
      # Arrange - add 2 rows to the mocked database connection
      cursor = mocked_connection.cursor.return_value
      cursor.fetchall.return_value = [(1,), (2,)] # Trailing commas turn the values into tuples instead of just integers

      # Act - call fetch with an example query and parameter
      query = "SELECT 1 WHERE id = %s"
      parameters = (10,)
      result = mocked_repository.fetch(query, parameters)

      # Assert - fetch result is correct and cursor closes (resource cleanup)
      assert result == [(1,), (2,)]
      cursor.execute.assert_called_once_with(query, parameters)
      cursor.close.assert_called_once()

   def test_closes_cursor_even_when_execute_raises(self, mocked_repository, mocked_connection):
      # Arrange 
      cursor = mocked_connection.cursor.return_value
      cursor.execute.side_effect = RuntimeError("test") # Makes calling cursor.execute throw an error 

      # Act
      with pytest.raises(RuntimeError, match="test"):
         mocked_repository.fetch("SELECT 1")

      # Assert
      cursor.close.assert_called_once()

   def test_default_params_is_empty_tuple(self, mocked_repository, mocked_connection):
      mocked_repository.fetch("SELECT 1")
      mocked_connection.cursor.return_value.execute.assert_called_once_with("SELECT 1", ())