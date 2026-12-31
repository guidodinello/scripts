"""
Tests for what open says when a project name is not registered.
"""

from pathlib import Path
from unittest.mock import create_autospec

import pytest

from open.open import OpenProjectCommand
from utils.configreader import ProjectEntry
from utils.sfm import sfm

PROJECTS = {"docker": ProjectEntry(Path("/projects/docker"))}


def test_close_names_are_suggested(capsys: pytest.CaptureFixture[str]) -> None:
    assert OpenProjectCommand("docke", PROJECTS).execute() == 1

    assert "Maybe you meant:\n\t* docker\n" in capsys.readouterr().out


def test_no_registered_projects_says_nothing_matched(
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert OpenProjectCommand("docke", {}).execute() == 1

    output = capsys.readouterr().out
    assert "Nothing matched" in output
    assert "Maybe you meant" not in output


def test_failed_matching_says_nothing_matched(
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    broken = create_autospec(sfm.find_most_similar_words, side_effect=RuntimeError)
    monkeypatch.setattr(sfm, "find_most_similar_words", broken)

    assert OpenProjectCommand("docke", PROJECTS).execute() == 1

    assert "Nothing matched" in capsys.readouterr().out
