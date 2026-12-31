"""
Tests for the sfm module's find_most_similar_words function.
"""

import importlib
import random

import pytest

from utils.sfm import sfm as selected_matcher

RUST_MATCHER = "fuzzy_string_matcher"
PYTHON_MATCHER = "utils.string_fuzzy_matcher"

# Few letters, so that ties and swapped neighbours are common. "é" is one code
# point, while "e" followed by "\u0301" (a combining accent) is two.
ALPHABET = ["a", "b", "e", "é", "\u0301", "ñ", "🙂", " "]


def _random_word(rng):
    return "".join(rng.choices(ALPHABET, k=rng.randint(0, 6)))


def _comparison_cases():
    """(obj_word, word_list, num_results): known edges, then seeded random ones."""
    rng = random.Random(1234)
    cases = [
        ("ab", [], 10),
        ("", ["", "a", ""], 10),
        ("ab", ["ba", "ab", "ab"], 0),
    ]
    for _ in range(300):
        word_list = [_random_word(rng) for _ in range(rng.randint(0, 20))]
        cases.append((_random_word(rng), word_list, rng.randint(0, 25)))
    return cases


@pytest.fixture(name="fsm", params=[RUST_MATCHER, PYTHON_MATCHER])
def fixture_fsm(request):
    """Each implementation; a missing Rust module is a failure, not a skip."""
    return importlib.import_module(request.param)


def test_rust_matcher_is_selected():
    """utils.sfm falls back to Python in silence, so check which one it picked."""
    assert selected_matcher.__name__ == RUST_MATCHER


def test_find_most_similar_words(fsm):
    """Test that find_most_similar_words returns expected results."""
    corpus = [
        "hello",
        "world",
        "foo",
        "bar",
        "baz",
        "qux",
        "quux",
        "corge",
        "grault",
        "garply",
        "waldo",
    ]

    # Test with a word similar to "hello"
    similar_to_hello = fsm.find_most_similar_words("helo", corpus, len(corpus))

    # Check that "hello" is the most similar word
    assert similar_to_hello[0].word == "hello"
    assert similar_to_hello[0].distance == 1

    # Test with a completely different word
    similar_to_yellow = fsm.find_most_similar_words("yellow", corpus, len(corpus))

    # Check that we get results ordered by similarity
    assert len(similar_to_yellow) > 0

    # Check that the results are sorted by distance (ascending)
    for i in range(1, len(similar_to_yellow)):
        assert similar_to_yellow[i - 1].distance <= similar_to_yellow[i].distance

    # Test with empty corpus
    empty_results = fsm.find_most_similar_words("test", [], 0)
    assert len(empty_results) == 0

    # Test with limit
    limited_results = fsm.find_most_similar_words("test", corpus, 3)
    assert len(limited_results) <= 3


def test_edge_cases(fsm):
    """Test edge cases for find_most_similar_words."""
    corpus = ["hello", "world", "test"]

    # Test with empty string
    empty_query = fsm.find_most_similar_words("", corpus, len(corpus))
    assert len(empty_query) > 0  # Should still return results

    # Test with query that matches exactly
    exact_match = fsm.find_most_similar_words("hello", corpus, len(corpus))
    assert exact_match[0].word == "hello"
    assert exact_match[0].distance == 0


def test_returns_ten_results_by_default(fsm):
    """Without num_results, the ten closest words come back."""
    word_list = [f"word{number}" for number in range(12)]

    assert len(fsm.find_most_similar_words("word", word_list)) == 10


def test_result_unpacks_into_word_and_distance(fsm):
    """A result behaves like a (word, distance) pair."""
    [result] = fsm.find_most_similar_words("helo", ["hello"], 1)

    word, distance = result

    assert (word, distance) == ("hello", 1)


@pytest.mark.parametrize("obj_word, word_list, num_results", _comparison_cases())
def test_rust_matches_python(obj_word, word_list, num_results):
    """The Python matcher is the reference: same words, distances and order."""
    rust = importlib.import_module(RUST_MATCHER)
    python = importlib.import_module(PYTHON_MATCHER)

    expected = python.find_most_similar_words(obj_word, word_list, num_results)
    results = rust.find_most_similar_words(obj_word, word_list, num_results)

    assert [(r.word, r.distance) for r in results] == expected
    assert [tuple(r) for r in results] == expected


if __name__ == "__main__":
    pytest.main()
