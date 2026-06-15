from pathlib import Path

from adif_csv_converter.adif import dumps_adif, parse_adif, parse_adif_header
from adif_csv_converter.cli import main as cli_main
from adif_csv_converter.csvio import read_csv, write_csv
from adif_csv_converter.converter import adif_to_csv, csv_to_adif


SAMPLE_ADIF = """
Demo header
<EOH>
<CALL:5>K1ABC <QSO_DATE:8>20260614 <TIME_ON:6>173000 <BAND:3>20m <MODE:3>SSB <COMMENT:11>Hello, CSV! <EOR>
<CALL:5>N0XYZ <QSO_DATE:8>20260615 <TIME_ON:6>010203 <FREQ:6>14.250 <MODE:2>CW <EOR>
"""


def test_parse_adif_records():
    records = parse_adif(SAMPLE_ADIF)
    assert len(records) == 2
    assert records[0]["CALL"] == "K1ABC"
    assert records[0]["COMMENT"] == "Hello, CSV!"
    assert records[1]["FREQ"] == "14.250"


def test_round_trip_adif_dump():
    records = parse_adif(SAMPLE_ADIF)
    text = dumps_adif(records)
    reparsed = parse_adif(text)
    assert reparsed == records


def test_adif_header_fields_are_not_exported_as_qso_fields():
    text = (
        "<ADIF_VER:5>3.1.4 <PROGRAMID:5>WSJTX <PROGRAMVERSION:6>2.7.0 <EOH>\n"
        "<CALL:5>K6LUM <QSO_DATE:8>20250713 <TIME_ON:6>012230 <EOR>\n"
    )
    records = parse_adif(text)

    assert records == [{"CALL": "K6LUM", "QSO_DATE": "20250713", "TIME_ON": "012230"}]
    assert parse_adif_header(text) == {
        "ADIF_VER": "3.1.4",
        "PROGRAMID": "WSJTX",
        "PROGRAMVERSION": "2.7.0",
    }


def test_file_conversions(tmp_path: Path):
    adif_path = tmp_path / "log.adi"
    csv_path = tmp_path / "log.csv"
    round_trip_path = tmp_path / "roundtrip.adi"

    adif_path.write_text(SAMPLE_ADIF, encoding="utf-8")
    assert adif_to_csv(adif_path, csv_path) == 2
    csv_text = csv_path.read_text(encoding="utf-8-sig")
    assert "CALL" in csv_text
    assert "K1ABC" in csv_text

    assert csv_to_adif(csv_path, round_trip_path) == 2
    assert parse_adif(round_trip_path.read_text(encoding="utf-8")) == parse_adif(SAMPLE_ADIF)


def test_extra_fields_are_separated_and_blank_column_is_discarded(tmp_path: Path):
    csv_path = tmp_path / "log.csv"
    records = [
        {
            "QSO_DATE": "20260614",
            "TIME_ON": "173000",
            "CALL": "K1ABC",
            "BAND": "20m",
            "MODE": "SSB",
            "EMAIL": "op@example.com",
            "WEB": "https://example.com",
        }
    ]

    write_csv(csv_path, records)
    header = csv_path.read_text(encoding="utf-8-sig").splitlines()[0].split(",")

    assert header == ["CALL", "MODE", "QSO_DATE", "TIME_ON", "BAND", "", "EMAIL", "WEB"]
    assert read_csv(csv_path) == records


def test_wsjtx_fields_stay_left_of_qrz_fields(tmp_path: Path):
    csv_path = tmp_path / "wsjtx.csv"
    records = parse_adif(
        "<call:5>K6LUM <gridsquare:0> <mode:3>FT8 <rst_sent:3>-07 "
        "<rst_rcvd:3>-07 <qso_date:8>20250713 <time_on:6>012230 "
        "<qso_date_off:8>20250713 <time_off:6>012342 <band:3>20m "
        "<freq:9>14.075332 <station_callsign:5>AK6IM "
        "<my_gridsquare:6>CM87UM <tx_pwr:2>10 <email:15>op@example.com <eor>"
    )

    write_csv(csv_path, records)
    header = csv_path.read_text(encoding="utf-8-sig").splitlines()[0].split(",")

    assert header == [
        "CALL",
        "GRIDSQUARE",
        "MODE",
        "RST_SENT",
        "RST_RCVD",
        "QSO_DATE",
        "TIME_ON",
        "QSO_DATE_OFF",
        "TIME_OFF",
        "BAND",
        "FREQ",
        "STATION_CALLSIGN",
        "MY_GRIDSQUARE",
        "TX_PWR",
        "",
        "EMAIL",
    ]


def test_cli_prints_adif_header_for_to_csv(tmp_path: Path, capsys):
    source = tmp_path / "log.adi"
    destination = tmp_path / "log.csv"
    source.write_text(
        "<ADIF_VER:5>3.1.4 <PROGRAMID:5>WSJTX <EOH>\n"
        "<CALL:5>K6LUM <QSO_DATE:8>20250713 <TIME_ON:6>012230 <EOR>\n",
        encoding="utf-8",
    )

    assert cli_main(["to-csv", str(source), str(destination)]) == 0

    output = capsys.readouterr().out
    assert "ADIF header:" in output
    assert "ADIF_VER: 3.1.4" in output
    assert "PROGRAMID: WSJTX" in output
    assert "Converted 1 record(s)" in output


def test_cli_silent_suppresses_output(tmp_path: Path, capsys):
    source = tmp_path / "log.adi"
    destination = tmp_path / "log.csv"
    source.write_text(
        "<ADIF_VER:5>3.1.4 <PROGRAMID:5>WSJTX <EOH>\n"
        "<CALL:5>K6LUM <QSO_DATE:8>20250713 <TIME_ON:6>012230 <EOR>\n",
        encoding="utf-8",
    )

    assert cli_main(["to-csv", str(source), str(destination), "--silent"]) == 0

    assert capsys.readouterr().out == ""
