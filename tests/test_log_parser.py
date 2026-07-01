from bootraider.core.log_parser import parse_line


def test_tagged_info_line():
    parsed = parse_line("[ INFO ]   5125 KB downloaded...")
    assert parsed.level == "INFO"
    assert parsed.text == "5125 KB downloaded..."
    assert parsed.progress is None


def test_tagged_ok_line():
    parsed = parse_line("[ OK ]   Downloaded 9739 KB.")
    assert parsed.level == "OK"
    assert parsed.text == "Downloaded 9739 KB."


def test_tagged_error_line_normalizes_to_err():
    parsed = parse_line("[ ERROR ] Something broke")
    assert parsed.level == "ERR"


def test_untagged_line_classified_by_keyword():
    assert parse_line("restore failed unexpectedly").level == "ERR"
    assert parse_line("device is ready").level == "OK"
    assert parse_line("preparing device...").level == "INFO"


def test_progress_extraction():
    parsed = parse_line("[ INFO ] Loading payloads...   50% (772096 / 1541440 bytes)")
    assert parsed.progress == 50


def test_progress_clamped_to_100():
    parsed = parse_line("weird line at 150%")
    assert parsed.progress == 100
