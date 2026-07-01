from bootraider.core.mock_backend import MockBackend


def _collect(action):
    lines: list[tuple[str, str]] = []
    progress: list[int] = []
    action(lambda level, text: lines.append((level, text)), progress.append)
    return lines, progress


def test_connection_status_reports_simulated_device():
    backend = MockBackend()
    assert "simulated" in backend.connection_status().lower()


def test_pwn_replays_log_and_progress():
    backend = MockBackend()
    lines, progress = _collect(backend.pwn)
    assert any(level == "OK" for level, _ in lines)
    assert progress == [0, 25, 50, 75, 100]


def test_erase_replays_log():
    backend = MockBackend()
    lines, _progress = _collect(backend.erase)
    assert any("Restore finished" in text for _, text in lines)


def test_boot_diag_replays_log():
    backend = MockBackend()
    lines, _progress = _collect(backend.boot_diag)
    assert any("Diagnostics mode" in text for _, text in lines)


def test_read_ios_replays_log():
    backend = MockBackend()
    lines, _progress = _collect(backend.read_ios)
    assert any("ECID" in text for _, text in lines)
