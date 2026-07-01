"""Entry point: `bootraider --simulate` or `bootraider --real`."""
from __future__ import annotations

import argparse
import sys

from bootraider.app import run
from bootraider.core.device_backend import DeviceBackend
from bootraider.core.mock_backend import MockBackend
from bootraider.core.real_backend import RealBackend


def _build_backend(simulate: bool) -> DeviceBackend:
    return MockBackend() if simulate else RealBackend()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="bootraider")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--simulate", action="store_true", help="Replay canned log output, no hardware required."
    )
    mode.add_argument(
        "--real", action="store_true", help="Drive actual connected hardware (default)."
    )
    args = parser.parse_args(argv)

    backend = _build_backend(simulate=args.simulate)
    return run(backend)


if __name__ == "__main__":
    sys.exit(main())
