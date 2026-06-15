# ADIF CSV Converter

Cross-platform utility for converting ham radio ADIF logs to and from CSV files
that open cleanly in Excel, Google Sheets, and Apple Numbers.

## Features

- Converts `.adi` / `.adif` files to UTF-8 CSV with a spreadsheet-friendly header row.
- Converts edited CSV files back to ADIF.
- Preserves unknown ADIF fields instead of dropping them.
- Includes both a simple native GUI and a command-line interface.
- Uses Python standard-library parsing and CSV writing for predictable packaged builds.

NumPy is not used here because ADIF and CSV logs are mostly structured text, not
numeric arrays. Keeping the converter dependency-light makes native packaging on
macOS, Windows, and Linux much easier.

## Run From Source

```bash
python3 -m adif_csv_converter.gui
```

CLI examples:

```bash
python3 -m adif_csv_converter.cli to-csv mylog.adi mylog.csv
python3 -m adif_csv_converter.cli to-adif mylog.csv mylog.adi
```

## Build Native Apps

Install build dependencies:

```bash
python3 -m pip install -e ".[build]"
```

Then build on each target operating system:

```bash
python3 scripts/build_native.py
```

The packaged app appears under `dist/`.

To build a command-line native executable instead of the GUI app:

```bash
python3 scripts/build_native.py --target cli
```

## Windows CLI For Friends

Windows users should not need to install Python. Build the CLI on Windows and
give them the whole `dist/adif-csv` folder as a zip. They should keep
`adif-csv.exe` and the `_internal` folder together.

From a Windows machine:

```powershell
py -3 -m pip install pyinstaller
py -3 scripts/build_native.py --target cli
Compress-Archive -Path dist\adif-csv\* -DestinationPath adif-csv-windows-cli.zip
```

Or push this project to GitHub and run the `Build Windows CLI` workflow. Download
the `adif-csv-windows-cli` artifact from the workflow run and send that zip.

Usage in PowerShell or Command Prompt:

```powershell
.\adif-csv.exe to-csv input.adi output.csv
.\adif-csv.exe to-adif input.csv output.adi
.\adif-csv.exe to-csv input.adi output.csv --silent
```

PyInstaller builds are platform-specific. Build the macOS `.app` on macOS, the
Windows `.exe` on Windows, and the Linux executable on Linux. For polished
installers, wrap the PyInstaller output with:

- macOS: `create-dmg` or a signed/notarized `.pkg`
- Windows: Inno Setup or WiX Toolset
- Linux: AppImage, Flatpak, or distro packages

## CSV Columns

Column names are ADIF field names such as `CALL`, `QSO_DATE`, `TIME_ON`, `BAND`,
`MODE`, and `COMMENT`. The converter normalizes column names to uppercase when
turning CSV back into ADIF.

## Test

```bash
python3 -m pip install -e ".[test]"
pytest
```
