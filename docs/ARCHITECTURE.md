# Architecture

BootRaider is a thin GUI layer over existing, external, open-source device tools. It contains no exploit code of its own.

```
bootraider/
  app.py             QApplication bootstrap, wires a DeviceBackend into MainWindow
  __main__.py        CLI entry point (--simulate / --real)
  ui/
    main_window.py    sidebar + status line + log console layout
    log_console.py    tagged, colored, auto-scrolling log widget
    theme.qss         dark theme stylesheet
  core/
    device_backend.py  DeviceBackend ABC: connection_status(), pwn(), erase(), boot_diag(), read_ios()
    real_backend.py     implements DeviceBackend against actual hardware via wrappers/
    mock_backend.py     implements DeviceBackend by replaying resources/mock_logs/*.log
    device_info.py      CPID -> chip -> pwn strategy (checkm8 vs. usbliter8 vs. unsupported)
    log_parser.py        classifies raw text lines into INFO/OK/ERR + extracts progress %
    worker.py             QThread wrapper streaming (level, text) / progress signals to the UI
    ipsw_api.py            read-only client for api.ipsw.me firmware lookups
  wrappers/
    pymobiledevice3_wrapper.py   device detection, lockdown info, diagnostics boot, restore
    gaster_wrapper.py             checkm8 pwn for A8-A11 + T2 (external `gaster` binary)
    usbliter8_wrapper.py           post-exploit control for A12/A13 (external `usbliter8ctl` binary)
    idevicerestore_wrapper.py       optional alternate erase/restore backend
    _common.py                       shared subprocess-streaming + binary-presence helpers
  resources/
    device_table.json    CPID -> {chip, family, examples}
    mock_logs/*.log        canned output for --simulate mode
```

## Data flow

1. `MainWindow` holds a `DeviceBackend` (either `RealBackend` or `MockBackend`, chosen at startup by `--simulate`/`--real`).
2. A button click calls `MainWindow._run_action(backend.<action>)`, which spins up an `ActionWorker` (QThread) running that backend method.
3. The backend method calls `emit_log(level, text)` / `emit_progress(pct)` as it goes — either directly (MockBackend replaying a log file) or via a wrapper's `stream_subprocess()` helper, which parses each subprocess stdout line through `log_parser.parse_line()`.
4. `ActionWorker` forwards those calls as Qt signals (`log_line`, `progress`) back to the UI thread, which `LogConsole.append_line()` renders and `QProgressBar` reflects.
5. On finish/failure the buttons re-enable and the status line refreshes via `connection_status()`.

## Why wrappers, not imports

`gaster`, `idevicerestore`, and `usbliter8ctl` are all external binaries with no stable Python API, so they're driven via `subprocess`. `pymobiledevice3` does have a Python API, but its internal module layout changes across releases; its console-script CLI is the documented stable surface, so the wrapper shells out to that too. This keeps every wrapper in `wrappers/` following the same shape: check the binary exists, stream its stdout through the shared parser.
