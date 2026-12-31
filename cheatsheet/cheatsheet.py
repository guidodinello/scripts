"""
Cheatsheet Manager

This script provides a command-line interface to manage and access cheatsheets
in Markdown format. Users can open specific cheatsheets using their names,
list all available cheatsheets, or receive suggestions for similar cheatsheet
names using fuzzy string matching.

Usage:
    python cheatsheet.py <cheatsheet_name>
    python cheatsheet.py -h | --help
    python cheatsheet.py -l | --list | --show_all

Options:
    <cheatsheet_name>      The name of the cheatsheet to be opened.
    -h, --help             Show usage documentation.
    -l, --list, --show_all List all available cheatsheet names.

Global Constants:
    - CHEATSHEETS_FOLDER:
        The folder path where cheatsheets in Markdown format are stored.
    - SIMILARITY_THRESHOLD: A threshold for fuzzy string matching similarity.

Author:
    guidodinello

"""

import os
import subprocess
import sys
from collections import Counter
from itertools import chain
from pathlib import Path

from logger import get_logger, init_logging

from utils import LOG_FILE, configreader
from utils.functional_utils import lazy_find
from utils.sfm import sfm

logger = get_logger(__name__)


PATH_DIR = os.path.join(os.path.dirname(__file__), ".env")

# Configurable Script Constants
CHEATSHEETS_FOLDER = configreader.read_mapping_file(PATH_DIR)["folder"].path
SIMILARITY_THRESHOLD = 4

USAGE_DOCS = f"""
Usage: cheatsheet <cheatsheet_name>

This command opens the <cheatsheet_name>.md
located under FOLDER using in VSCode.
If no file matches <cheatsheet_name>.md, it will show an error
and print a list of similar files.

FOLDER={CHEATSHEETS_FOLDER}
"""


def cheatsheets():
    extensions = ["*.md", "*.txt", "*.pdf"]
    return chain(*(Path(CHEATSHEETS_FOLDER).glob(ext) for ext in extensions))


def open_cheatsheet(cheatsheet_path: Path):
    path = os.path.join(CHEATSHEETS_FOLDER, cheatsheet_path)
    # subprocess.run(["code", path], check=True)
    subprocess.run(["xdg-open", path], check=True)


def suggestions(names: list[str], candidates: list[Path]) -> list[tuple[str, Path]]:
    """Pairs each suggested name with its own file. docker.md and docker.pdf
    share a name, so those are labelled with their extension."""
    repeats = Counter(x.stem.lower() for x in candidates)
    unused = list(candidates)
    pairs = []
    for name in names:
        path = next(x for x in unused if x.stem.lower() == name)
        unused.remove(path)
        pairs.append((path.name if repeats[name] > 1 else name, path))
    return pairs


if __name__ == "__main__":
    init_logging(log_file=LOG_FILE)

    if len(sys.argv) != 2:
        print(USAGE_DOCS)
        sys.exit(1)

    match sys.argv[1]:
        case "-h" | "--help":
            print(USAGE_DOCS)
            sys.exit(1)
        case "-l" | "--list" | "--show_all":
            print("Available cheatsheets:")
            for cheatsheet in cheatsheets():
                print(f"\t* {cheatsheet.stem}")
            sys.exit(1)
        case cheatsheet_name:
            cheatsheet_name = cheatsheet_name.lower()  # pylint: disable=C0103

            cheatsheet_file = lazy_find(
                lambda x: x.stem.lower() == cheatsheet_name,
                cheatsheets(),
            )

            if cheatsheet_file is not None:
                open_cheatsheet(cheatsheet_file)
                sys.exit(0)

            files = list(cheatsheets())
            similar = sfm.find_most_similar_words(  # type: ignore[attr-defined]
                cheatsheet_name,
                [x.stem.lower() for x in files],
                3,
            )
            if not similar:
                print("Cheatsheet not found, and nothing matched it.")
                sys.exit(1)

            print("Cheatsheet not found. Maybe you meant:")
            recommendations = list(
                filter(lambda x: x.distance < SIMILARITY_THRESHOLD, similar),
            )
            # if no good enough recommendations, show first similar
            words = [x.word for x in recommendations or similar[:1]]
            offered = suggestions(words, files)
            for index, (label, _) in enumerate(offered, start=1):
                print(f"\t{index}- {label}")

            read = input("Open a similar cheatsheet? [number/n] ")
            if read == "n":
                sys.exit(1)

            try:
                index = int(read)
                if not 1 <= index <= len(offered):
                    raise IndexError(index)
                open_cheatsheet(offered[index - 1][1])
                sys.exit(0)
            except ValueError, IndexError:
                print("Invalid input!")
                sys.exit(1)
