"""The per-turn terminal scope expands ``${VAR}`` refs in ``terminal:`` like the standalone bridge.

``build_profile_terminal_scope`` reads ``config.yaml`` raw (to fail closed on an unparseable file), so a
``terminal.cwd: ${HERMES_HOME}/..`` used to reach the terminal verbatim: every routed turn logged
``TERMINAL_CWD does not exist`` and ran in the process cwd, or its first ``cd`` failed.
"""

from pathlib import Path

import pytest

from hermes_cli import managed_scope
from tools.terminal_scope import build_profile_terminal_scope


@pytest.fixture
def profile(tmp_path, monkeypatch):
    managed = tmp_path / "managed"
    managed.mkdir()
    monkeypatch.setenv("HERMES_MANAGED_DIR", str(managed))
    managed_scope.invalidate_managed_cache()
    home = tmp_path / "profiles" / "work"
    home.mkdir(parents=True)
    yield home
    managed_scope.invalidate_managed_cache()


def _config(home: Path, body: str) -> None:
    (home / "config.yaml").write_text(body, encoding="utf-8")


def test_hermes_home_ref_names_the_scoped_profile(profile, tmp_path, monkeypatch):
    # The multiplexer's process env carries the LAUNCH profile's home, not the routed one.
    monkeypatch.setenv("HERMES_HOME", str(tmp_path / "launch-home"))
    _config(profile, "terminal:\n  cwd: ${HERMES_HOME}/workspace\n")

    scope = build_profile_terminal_scope(profile)

    assert scope["TERMINAL_CWD"] == f"{profile}/workspace"


def test_other_env_refs_expand_like_the_standalone_bridge(profile, tmp_path, monkeypatch):
    monkeypatch.setenv("NYX_TEST_WORKDIR", str(tmp_path / "work dir"))
    _config(profile, "terminal:\n  cwd: ${NYX_TEST_WORKDIR}\n")

    scope = build_profile_terminal_scope(profile)

    assert scope["TERMINAL_CWD"] == str(tmp_path / "work dir")
