from __future__ import annotations

import pytest
import sqlite3
import subprocess
import sys
import tomllib

from pathlib import Path

from personal_budget.configuration import ConfigurationError, load_config
from personal_budget.persistence.connection import DatabaseError, connect
from personal_budget.persistence.migrations import CURRENT_SCHEMA_VERSION, migrate
import personal_budget.persistence.connection as db_connection


def test_config_uses_configured_external_data_directory(tmp_path: Path) -> None:
    project = tmp_path / "project"
    project.mkdir()
    external = tmp_path / "private-data"

    config = load_config(project, {"PERSONALBUDGET_DATA_DIR": str(external)})

    assert config.data_dir == external.resolve()
    assert config.database_path == external.resolve() / "personalbudget.sqlite3"
    assert external.is_dir()


@pytest.mark.skipif(
    sys.platform != "win32",
    reason="Windows default data directory behavior is Windows-specific",
)
def test_config_uses_windows_local_app_data_by_default(tmp_path: Path) -> None:
    project = tmp_path / "project"
    project.mkdir()

    config = load_config(project, {"LOCALAPPDATA": str(tmp_path / "Local")})

    assert config.data_dir == (tmp_path / "Local" / "PersonalBudget").resolve()


def test_config_rejects_project_local_path(tmp_path: Path) -> None:
    project = tmp_path / "project"
    project.mkdir()

    with pytest.raises(ConfigurationError, match="outside the project"):
        load_config(project, {"PERSONALBUDGET_DATA_DIR": str(project / "data")})


def test_config_reports_unwritable_path_without_falling_back(
    tmp_path: Path,
) -> None:
    project = tmp_path / "project"
    project.mkdir()

    occupied_file = tmp_path / "not-a-directory"
    occupied_file.write_text("synthetic", encoding="utf-8")

    with pytest.raises(
        ConfigurationError,
        match="unavailable or not writable",
    ):
        load_config(
            project,
            {
                "PERSONALBUDGET_DATA_DIR": str(
                    occupied_file / "child"
                )
            },
        )

    # The app must not silently create a database inside the project.
    assert not (project / "personalbudget.sqlite3").exists()
    assert not (project / "data" / "personalbudget.sqlite3").exists()

def test_database_initializes_and_enforces_foreign_keys(tmp_path: Path) -> None:
    path = tmp_path / "foundation.sqlite3"
    with connect(path) as connection:
        assert connection.execute("PRAGMA foreign_keys").fetchone()[0] == 1
        connection.execute("CREATE TABLE parent (id INTEGER PRIMARY KEY)")
        connection.execute(
            "CREATE TABLE child (parent_id INTEGER REFERENCES parent(id))"
        )
        with pytest.raises(sqlite3.IntegrityError):
            connection.execute("INSERT INTO child (parent_id) VALUES (404)")


def test_migration_is_repeatable_and_records_version(tmp_path: Path) -> None:
    with connect(tmp_path / "foundation.sqlite3") as connection:
        assert migrate(connection) == CURRENT_SCHEMA_VERSION
        assert migrate(connection) == CURRENT_SCHEMA_VERSION
        versions = connection.execute(
            "SELECT version FROM schema_migrations ORDER BY version"
        ).fetchall()

    assert [row[0] for row in versions] == list(
        range(1, CURRENT_SCHEMA_VERSION + 1)
    )

def test_migration_failure_is_wrapped_and_rolled_back(tmp_path: Path) -> None:
    with connect(tmp_path / "foundation.sqlite3") as connection:
        connection.execute(
            "CREATE TABLE schema_migrations (version TEXT NOT NULL UNIQUE)"
        )
        connection.execute("INSERT INTO schema_migrations (version) VALUES ('bad')")
        connection.commit()

        with pytest.raises(DatabaseError, match="initialization or migration failed"):
            migrate(connection)

        assert connection.execute(
            "SELECT version FROM schema_migrations"
        ).fetchone()[0] == "bad"


def test_database_open_error_does_not_expose_filesystem_path(tmp_path: Path) -> None:
    path = tmp_path / "missing-parent" / "database.sqlite3"

    with pytest.raises(DatabaseError) as error:
        connect(path)

    assert str(path) not in str(error.value)


def test_streamlit_configuration_binds_to_localhost() -> None:
    config_path = Path(__file__).parents[1] / ".streamlit" / "config.toml"
    with config_path.open("rb") as f:
        config = tomllib.load(f)

    assert config["server"]["address"] == "127.0.0.1"


@pytest.mark.parametrize(
    "relative_path",
    [
        "sample.db",
        "sample.db-journal",
        "sample.sqlite3",
        "sample.sqlite3-wal",
        "sample.bak",
        "sample.backup",
        "sample.xlsx",
        "sample.xlsm",
        "sample.csv",
        "exports/report.xlsx",
        "backups/copy.sqlite3",
        "data/temp-import.xlsx",
        "debug.log",
    ],
)

def test_gitignore_excludes_sensitive_generated_files(relative_path: str) -> None:
    project = Path(__file__).parents[1]
    result = subprocess.run(
        ["git", "check-ignore", "-q", relative_path],
        cwd=project,
        check=False,
    )
    assert result.returncode == 0, f"Expected {relative_path} to be excluded by .gitignore"


def test_unexpected_database_error_closes_connection(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    class FakeConnection:
        def __init__(self) -> None:
            self.closed = False
            self.row_factory = None

        def execute(self, sql: str):
            raise sqlite3.OperationalError(
                "synthetic database failure"
            )

        def close(self) -> None:
            self.closed = True

    fake_connection = FakeConnection()

    monkeypatch.setattr(
        db_connection.sqlite3,
        "connect",
        lambda *args, **kwargs: fake_connection,
    )

    with pytest.raises(
        DatabaseError,
        match="local database could not be opened",
    ):
        db_connection.connect(
            tmp_path / "synthetic.sqlite3"
        )

    assert fake_connection.closed