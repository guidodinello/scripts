from typing import TYPE_CHECKING

from logger import get_logger

logger = get_logger(__name__)

if TYPE_CHECKING:
    # Type checkers read fuzzy_string_matcher.pyi and skip the fallback below.
    import fuzzy_string_matcher as sfm
else:
    try:
        # using the rust module
        import fuzzy_string_matcher as sfm

        logger.debug("Using Rust utils module")
    except ImportError:
        # fallback to the python module
        import utils.string_fuzzy_matcher as sfm

        logger.debug(
            "Rust implementation <fuzzy_string_matcher> not found using "
            "Python implementation <utils.string_fuzzy_matcher>",
        )

__all__ = ["sfm"]
