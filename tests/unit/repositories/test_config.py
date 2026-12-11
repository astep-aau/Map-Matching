import pytest
from map_matching.repositories.config import Settings

class TestEnvLoading:
   # "monkeypatch" is a built-in fixture in pytest that lets you safely and temporarily modify code behavior, attributes, dictionaries, or environment variables during a test. In this example, it "monkeypatch" is used to temporarily change the environment variables.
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

      # Assert - the loaded env is the same as the overrides
      assert (s.db_password, s.db_host, s.db_port, s.db_name, s.db_user) == (
         newPassword, newHost, newPort, newName, newUser,
      )