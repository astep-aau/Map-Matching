import pytest
from map_matching.repositories.config import Settings

class TestConfig:

   def test_reads_env_overrides(self, monkeypatch):

      # Arrange - overrides the .env file with new values
      newPassword = "p"
      newHost = "internal"
      newPort = 12345
      newName = "other"
      newUser = "alice"
      monkeypatch.setenv("DB_PASSWORD", newPassword)
      monkeypatch.setenv("DB_HOST", newHost)
      monkeypatch.setenv("DB_PORT", str(newPort))
      monkeypatch.setenv("DB_NAME", newName)
      monkeypatch.setenv("DB_USER", newUser)

      # Act - loads the env
      s = Settings.load_env_info()

      # Assert
      assert (s.db_password, s.db_host, s.db_port, s.db_name, s.db_user) == (
         newPassword, newHost, newPort, newName, newUser,
      )