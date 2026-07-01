from bootraider.core.mock_backend import MockBackend
from bootraider.ui.main_window import MainWindow


def test_main_window_launches_with_expected_buttons(qtbot):
    window = MainWindow(MockBackend())
    qtbot.addWidget(window)

    assert window.pwn_button.isEnabled()
    assert window.erase_button.isEnabled()
    assert window.boot_diag_button.isEnabled()
    assert window.read_ios_button.isEnabled()
    assert not window.ramdisk_button.isEnabled()
    assert "Connected" in window.status_label.text()


def test_clear_log_empties_console(qtbot):
    window = MainWindow(MockBackend())
    qtbot.addWidget(window)

    window.log_console.append_line("INFO", "hello")
    assert "hello" in window.log_console.toPlainText()

    window._on_clear_log()
    assert window.log_console.toPlainText() == ""
    assert window.progress_bar.value() == 0


def test_read_ios_action_streams_log_lines(qtbot):
    window = MainWindow(MockBackend())
    qtbot.addWidget(window)

    window._on_read_ios()

    qtbot.waitUntil(lambda: window.read_ios_button.isEnabled(), timeout=5000)
    assert "ECID" in window.log_console.toPlainText()
