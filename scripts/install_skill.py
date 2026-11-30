#!/usr/bin/env python3
"""Install the repository's skill into Codex's personal skills directory."""

import argparse
import os
import shutil
import tempfile
from pathlib import Path


NAME = "lightspeed-to-odoo"
SOURCE = Path(__file__).resolve().parents[1] / "skills" / NAME


def install(home, replace):
    directory = home / "skills"
    destination = directory / NAME
    if destination.is_symlink() or (destination.exists() and not destination.is_dir()):
        raise ValueError(f"Expected a real skill directory at {destination}")
    if destination.is_dir() and not replace:
        raise ValueError(f"{destination} already exists. Use --replace to save a backup and update it.")

    directory.mkdir(parents=True, exist_ok=True)
    backup = None
    with tempfile.TemporaryDirectory(prefix=".skill-install-", dir=home) as temporary:
        stage = Path(temporary) / NAME
        shutil.copytree(SOURCE, stage, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store"))
        if destination.is_dir():
            history = home / "skill-backups"
            history.mkdir(exist_ok=True)
            backup = Path(tempfile.mkdtemp(prefix=f"{NAME}-", dir=history)) / NAME
            destination.rename(backup)
        try:
            stage.rename(destination)
        except OSError:
            if backup is not None:
                backup.rename(destination)
            raise
    return destination, backup


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--codex-home", type=Path,
                        default=Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex"))
    parser.add_argument("--replace", action="store_true", help="Back up and update an installed copy")
    args = parser.parse_args()
    try:
        destination, backup = install(args.codex_home.expanduser().resolve(), args.replace)
    except (OSError, ValueError) as error:
        parser.exit(2, f"Skill install: {error}\n")
    print(f"Installed {destination}")
    if backup:
        print(f"Previous version saved in {backup}")


if __name__ == "__main__":
    main()
