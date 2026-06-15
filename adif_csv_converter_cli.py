"""Script entrypoint for native CLI packagers such as PyInstaller."""

from adif_csv_converter.cli import main


if __name__ == "__main__":
    raise SystemExit(main())
