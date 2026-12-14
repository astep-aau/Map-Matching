import pytest

from map_matching.repositories.config import Settings


class TestEnvLoading:
   def test_reads_env_overrides(self, monkeypatch):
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

      settings = Settings.load_env_info()

      assert settings.db_password == newPassword
      assert settings.db_host == newHost
      assert settings.db_port == newPort
      assert settings.db_name == newName
      assert settings.db_user == newUser