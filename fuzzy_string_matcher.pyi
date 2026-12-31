"""Types of the Rust module built from rust_utils/fuzzy_string_matcher."""

from collections.abc import Iterator, Sequence
from typing import final

__all__ = ["WordDistance", "find_most_similar_words"]

@final
class WordDistance:
    @property
    def word(self) -> str: ...
    @property
    def distance(self) -> int: ...
    def __iter__(self) -> Iterator[str | int]: ...

def find_most_similar_words(
    obj_word: str,
    # A plain str is a Sequence[str], so it type checks, but raises TypeError.
    word_list: Sequence[str],
    num_results: int = 10,
) -> list[WordDistance]: ...
