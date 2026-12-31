"""Informational CLI only; does not discover or inspect a workspace."""

import argparse
from importlib.metadata import version


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="version",
                        version=version("gsa-agentic-workflows"))
    parser.parse_args()
    parser.print_help()
    return 0
