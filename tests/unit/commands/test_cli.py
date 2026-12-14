import pytest
import typer
from types import SimpleNamespace

import map_matching.commands.cli as cli


class TestRegisterCommand:
   def test_registers_app(self, mocker):
      mocked_app = mocker.patch("map_matching.commands.cli.app")
      mocker.patch(
         "map_matching.commands.cli.pkgutil.iter_modules",
         return_value=[SimpleNamespace(name="app")],
      )
      mocker.patch(
         "map_matching.commands.cli.importlib.import_module",
         return_value=SimpleNamespace(app=mocker.MagicMock(spec=typer.Typer)),
      )

      cli.register_commands()

      mocked_app.add_typer.assert_called_once()
      mocked_app.command.assert_not_called()

   def test_registers_a_command(self, mocker):
      mocked_app = mocker.patch("map_matching.commands.cli.app")
      mocker.patch(
         "map_matching.commands.cli.pkgutil.iter_modules",
         return_value=[SimpleNamespace(name="command_1")],
      )
      mocker.patch(
         "map_matching.commands.cli.importlib.import_module",
         return_value=SimpleNamespace(command_1=lambda: None),
      )

      cli.register_commands()

      mocked_app.add_typer.assert_not_called()
      mocked_app.command.assert_called_once_with("command_1")

   def test_raises_when_nothing_registrable(self, mocker):
      mocked_app = mocker.patch("map_matching.commands.cli.app")
      mocker.patch(
         "map_matching.commands.cli.pkgutil.iter_modules",
         return_value=[SimpleNamespace(name="orphan")],
      )
      mocker.patch(
         "map_matching.commands.cli.importlib.import_module",
         return_value=SimpleNamespace(something_else=lambda: None),
      )

      with pytest.raises(RuntimeError):
         cli.register_commands()

      mocked_app.add_typer.assert_not_called()
      mocked_app.command.assert_not_called()
      
      