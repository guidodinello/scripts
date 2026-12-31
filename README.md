[![CI](https://github.com/guidodinello/scripts/actions/workflows/ci.yml/badge.svg)](https://github.com/guidodinello/scripts/actions/workflows/ci.yml)

### Description

Collection of useful scripts that I made to automate various tasks.

### Installation

Requires Python 3.14 (uv downloads it). Installing also builds a Rust extension.

You can install the scripts using the Makefile:

```bash
# Basic installation
make install

# Installation with development tools
make install-dev
```

`cheatsheet` reads the folder to look in from `cheatsheet/.env`. On a new clone, create it from the example (`-n` keeps one you already have) and set `folder=` to the absolute path of your cheatsheets (`~` is not expanded):

```bash
cp -n cheatsheet/.env.example cheatsheet/.env
```

After installation, you can set up shell aliases and completions:

```bash
make setup
```

This will add aliases to your shell configuration file (`.bashrc` or `.zshrc`) and create shell completions for better command-line experience. You'll need to run `source ~/.bashrc` (or `source ~/.zshrc`) after setup to apply the changes.

The setup creates aliases for each script, allowing you to call them from anywhere in the terminal:

```bash
open <project_key>
cheatsheet <cheatsheet_name>
organize
```

### Available Scripts

- **open**: Quickly navigate to your projects with file manager and VS Code
  - Register a custom command to run in parallel when opening a project (e.g. spinning up a docker container), via `--add_entry key path --command "..."` or `--set_command key "..."` for an already registered project.
- **cheatsheet**: Access your markdown cheatsheets with fuzzy matching
- **organize**: Command-line utilities for organizing files

### Development

If you want to contribute to this project, you can do so by forking the repository and creating a pull request.

You can set up the development environment with:

```bash
make install-dev
```

This will install all development dependencies and set up pre-commit hooks.

To run the tests:

```bash
make test
```

For code quality checks:

```bash
make lint
make format
```

The Rust code has its own checks, the same three CI runs. Building it needs a Python, and `uv run` hands cargo the project's one:

```bash
cd rust_utils/fuzzy_string_matcher
cargo fmt --check
CARGO_BUILD_WARNINGS=deny uv run cargo clippy --all-targets --locked  # Cargo 1.97+
uv run cargo test --locked
```

### Performance with Rust

The fuzzy string matcher has a Rust implementation, which `make install` and `make install-dev` build. If it can't be imported, the scripts use the Python one without saying so. To check which one is in use:

```bash
.venv/bin/python -c "from utils.sfm import sfm; print(sfm.__name__)"
```

`fuzzy_string_matcher` is the Rust one; `utils.string_fuzzy_matcher` is the Python one.

### Future Improvements

- [x] Allow the user to add some custom command to the open script (and persist it). For instance, if some project needs to spin up a database docker container, that would be useful.
- [x] Add more comprehensive logging — swapped the bespoke logger for the shared [`logger`](https://github.com/guidodinello/logger) package (also used by `claude-client`/`claude-web-backup`): per-module loggers via `get_logger(__name__)`, TTY-aware color, and a single size-rotated `logs/scripts.log` instead of one unbounded file per day.
- [x] Implement unit testing — a `tests/` suite already exists and runs in CI (see the CI badge above); currently covers both fuzzy string matchers and the `cheatsheet` suggestion prompt.
- [ ] Add more scripts
