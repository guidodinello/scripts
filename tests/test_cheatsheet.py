"""
Tests for picking a suggestion when the cheatsheet name is not found.
"""

import runpy
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from unittest.mock import create_autospec

import logger
import pytest

from utils import configreader

# Distances from "docke" are 1, 2 and 3, so the suggestion order is fixed.
CHEATSHEETS = ["docker", "dockers", "dockerxy"]

Run = Callable[[str, str], tuple[int, list[str]]]


@pytest.fixture(name="run_cheatsheet")
def fixture_run_cheatsheet(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Run:
    """Runs the script on synthetic cheatsheets; returns exit code and opened files."""
    for name in CHEATSHEETS:
        (tmp_path / f"{name}.md").touch()

    # The script reads its .env on import; answering here keeps the real one closed.
    read_config = create_autospec(
        configreader.read_mapping_file,
        return_value={"folder": configreader.ProjectEntry(tmp_path)},
    )
    launcher = create_autospec(subprocess.run)
    monkeypatch.setattr(configreader, "read_mapping_file", read_config)
    monkeypatch.setattr(logger, "init_logging", create_autospec(logger.init_logging))
    monkeypatch.setattr(subprocess, "run", launcher)

    def run(query: str, answer: str) -> tuple[int, list[str]]:
        monkeypatch.setattr(sys, "argv", ["cheatsheet", query])
        monkeypatch.setattr("builtins.input", lambda _: answer)
        with pytest.raises(SystemExit) as exit_info:
            runpy.run_module("cheatsheet.cheatsheet", run_name="__main__")
        opened = [Path(call.args[0][1]).name for call in launcher.call_args_list]
        return exit_info.value.code, opened

    return run


def test_suggestions_are_numbered_from_one(
    run_cheatsheet: Run,
    capsys: pytest.CaptureFixture[str],
) -> None:
    run_cheatsheet("docke", "n")

    assert "\t1- docker\n\t2- dockers\n\t3- dockerxy\n" in capsys.readouterr().out


@pytest.mark.parametrize(
    ("answer", "opened"),
    [("1", "docker.md"), ("2", "dockers.md"), ("3", "dockerxy.md")],
)
def test_number_opens_the_suggestion_shown_next_to_it(
    run_cheatsheet: Run,
    answer: str,
    opened: str,
) -> None:
    assert run_cheatsheet("docke", answer) == (0, [opened])


@pytest.mark.parametrize("answer", ["0", "-1", "-2", "4", "x", ""])
def test_answer_outside_the_list_is_refused(
    run_cheatsheet: Run,
    capsys: pytest.CaptureFixture[str],
    answer: str,
) -> None:
    assert run_cheatsheet("docke", answer) == (1, [])
    assert "Invalid input!" in capsys.readouterr().out


@pytest.mark.parametrize("answer", ["0", "-1", "2"])
def test_number_outside_a_single_suggestion_is_refused(
    run_cheatsheet: Run,
    answer: str,
) -> None:
    # Nothing is close to this name, so only the nearest one is offered.
    assert run_cheatsheet("zzzzzzzzzz", answer) == (1, [])
