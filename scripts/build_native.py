"""Build native app bundles with PyInstaller.

Run this script on each target OS to produce a native artifact for that OS:

    python scripts/build_native.py

PyInstaller cannot cross-compile, so macOS, Windows, and Linux builds need to be
created on their respective platforms.
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path


APP_NAME = "ADIF CSV Converter"
CLI_NAME = "adif-csv"


def main() -> int:
    parser = argparse.ArgumentParser(description="Build native ADIF CSV Converter artifacts.")
    parser.add_argument(
        "--target",
        choices=["gui", "cli"],
        default="gui",
        help="Build the GUI app bundle or command-line executable.",
    )
    args = parser.parse_args()

    probe = subprocess.run(
        [sys.executable, "-m", "PyInstaller", "--version"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=False,
    )
    if probe.returncode != 0:
        print("PyInstaller is not installed. Install build dependencies with: python -m pip install -e .[build]")
        return 1

    cache_dir = Path(__file__).resolve().parents[1] / "work" / "pyinstaller-cache"
    env = os.environ.copy()
    env["PYINSTALLER_CONFIG_DIR"] = str(cache_dir)

    if args.target == "cli":
        command = [
            sys.executable,
            "-m",
            "PyInstaller",
            "--noconfirm",
            "--clean",
            "--name",
            CLI_NAME,
            "adif_csv_converter_cli.py",
        ]
        return subprocess.call(command, cwd=Path(__file__).resolve().parents[1], env=env)

    command = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--clean",
        "--windowed",
        "--name",
        APP_NAME,
        "adif_csv_converter_app.py",
    ]
    return subprocess.call(command, cwd=Path(__file__).resolve().parents[1], env=env)


if __name__ == "__main__":
    raise SystemExit(main())
