#!/usr/bin/env python3
"""CloudPulse — cloud-like dark desktop utility for Windows.

Usage
-----
    python main.py                 # live mode (tweaks unlock on click)
    python main.py --preview       # read-only preview: tweaks hard-locked
    python main.py --screenshot out.png --auto-exit 3
                                    # headless-ish UI capture for tests

Safety
------
Nothing in this file applies a tweak. Tweaks only ever run from the
Boost tab's explicit "Apply Selected" button in live mode, and every
path goes through :func:`core.safety.require_live`.
"""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

# make the project root importable no matter how it was launched
ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

log = logging.getLogger("cloudpulse")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="cloudpulse",
        description="CloudPulse — PC profile boost + telemetry + ping radar",
    )
    parser.add_argument(
        "--preview", action="store_true",
        help="read-only preview mode: all system tweaks are locked",
    )
    parser.add_argument(
        "--screenshot", metavar="PATH", default=None,
        help="save a PNG of the main window after it settles, then exit",
    )
    parser.add_argument(
        "--auto-exit", type=float, metavar="SECONDS", default=0,
        help="close the app automatically after SECONDS (0 = never)",
    )
    parser.add_argument(
        "--page", type=int, default=0, metavar="N",
        help="open on page N (0 Boost, 1 Monitor, 2 Network, 3 Games, "
             "4 Drivers, 5 Toolbox, 6 Updates, 7 Settings)",
    )
    parser.add_argument(
        "--shot-delay", type=float, default=1.6, metavar="SECONDS",
        help="how long to wait before --screenshot fires (default 1.6)",
    )
    parser.add_argument(
        "--verbose", action="store_true",
        help="debug logging to the console",
    )
    return parser.parse_args(argv)


def _apply_preview_flag(preview: bool) -> None:
    from core import safety

    if preview:
        safety.set_preview(True)


# kept open for the whole run: faulthandler writes into it on a hard crash
_CRASH_STREAM = None


def _install_crash_handlers() -> Path:
    """Log every uncaught exception (and native crash) to a temp file.

    ``sys.excepthook`` covers the main thread, ``threading.excepthook``
    covers worker threads and ``faulthandler`` dumps the Python stacks on
    a hard native fault - so a frozen .exe never dies silently.
    """
    global _CRASH_STREAM
    import faulthandler
    import tempfile
    import threading
    import traceback

    log_path = Path(tempfile.gettempdir()) / "cloudpulse_crash.log"
    try:
        _CRASH_STREAM = open(log_path, "a", encoding="utf-8", errors="replace")
        faulthandler.enable(file=_CRASH_STREAM, all_threads=True)
    except Exception:  # noqa: BLE001 - diagnostics must never block startup
        _CRASH_STREAM = None

    def _write(text: str) -> None:
        try:
            if _CRASH_STREAM is not None:
                _CRASH_STREAM.write(text)
                _CRASH_STREAM.flush()
        except Exception:  # noqa: BLE001
            pass
        try:
            log.error(text.rstrip())
        except Exception:  # noqa: BLE001
            pass

    def _excepthook(exc_type, exc, tb) -> None:
        _write("".join(traceback.format_exception(exc_type, exc, tb)))

    def _thread_hook(args) -> None:
        name = getattr(args.thread, "name", "?") if args.thread else "?"
        _write(f"--- thread {name} ---\n" + "".join(
            traceback.format_exception(args.exc_type, args.exc_value,
                                       args.exc_traceback)))

    sys.excepthook = _excepthook
    threading.excepthook = _thread_hook
    return log_path


def _capture(window, path: str, delay_ms: int = 1600) -> None:
    """Grab the window once the first telemetry tick has landed."""
    from PyQt6.QtCore import QTimer
    from PyQt6.QtGui import QPixmap

    def _shot() -> None:
        try:
            pixmap = window.grab()
            target = Path(path)
            target.parent.mkdir(parents=True, exist_ok=True)
            if pixmap.save(str(target), "PNG"):
                log.info("screenshot saved to %s", target)
            else:
                log.error("screenshot could not be written to %s", target)
        except Exception:  # noqa: BLE001
            log.exception("screenshot failed")

    QTimer.singleShot(delay_ms, _shot)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    from core import config as config_mod

    from utils.logging_setup import setup_logging

    level = logging.DEBUG if args.verbose else logging.INFO
    setup_logging(config_mod.APP_DIR, level=level)
    crash_log = _install_crash_handlers()
    log.info("crash diagnostics -> %s", crash_log)
    _apply_preview_flag(args.preview)

    from core import config, safety

    cfg = config.store
    mode = "PREVIEW (read-only)" if safety.is_preview() else "LIVE"
    log.info("CloudPulse v%s starting — mode=%s",
             cfg.get("app.version", "2.0.2"), mode)

    from PyQt6.QtCore import Qt, QTimer
    from PyQt6.QtWidgets import QApplication

    from ui import theme
    from ui.main_window import SETTINGS_INDEX, MainWindow
    from utils import i18n

    # language first: every page builds its labels already translated
    i18n.set_language(str(cfg.get("ui.language", "ru")))

    # restore the persisted palette / accent / glow / density
    if not theme.set_theme(str(cfg.get("theme.selected", "obsidian"))):
        theme.set_theme(theme.DEFAULT_THEME)
    saved_accent = cfg.get("theme.accent")
    if isinstance(saved_accent, str) and saved_accent.startswith("#"):
        theme.set_accent(saved_accent)
    theme.set_glow(bool(cfg.get("theme.glow", True)))
    theme.set_density(str(cfg.get("ui.density", "comfortable")))

    QApplication.setAttribute(
        Qt.ApplicationAttribute.AA_DontUseNativeMenuBar, True)
    app = QApplication(sys.argv[:1])
    app.setApplicationName("CloudPulse")
    app.setOrganizationName("CloudPulse")
    app.setStyle("Fusion")
    app.setStyleSheet(theme.build_stylesheet())

    from ui.icons import app_icon

    app.setWindowIcon(app_icon())

    window = MainWindow(cfg, preview=safety.is_preview(),
                        version=str(cfg.get("app.version", "2.0.2")))
    window.switch_page(max(0, min(SETTINGS_INDEX, args.page)))
    window.show()

    if args.screenshot:
        _capture(window, args.screenshot,
                 delay_ms=int(max(0.2, args.shot_delay) * 1000))

    if args.auto_exit > 0:
        QTimer.singleShot(int(args.auto_exit * 1000), window.close)

    log.info("window shown (page=%s)", args.page)
    code = app.exec()

    # Controlled teardown: PyQt6 + QThread objects must be destroyed while
    # QApplication is still alive, otherwise the interpreter's GC hits a
    # use-after-free on exit (access violation 0xC0000409).
    try:
        stack = getattr(window, "stack", None)
        if stack is not None:
            for i in range(stack.count()):
                page = stack.widget(i)
                shutdown = getattr(page, "shutdown", None)
                if callable(shutdown):
                    shutdown()
    except Exception:  # noqa: BLE001
        log.debug("page teardown failed", exc_info=True)
    worker = getattr(window, "telemetry_worker", None)
    if worker is not None:
        worker.stop()
        worker.wait(3000)
    window.hide()
    window.setParent(None)
    window.deleteLater()
    del window
    app.processEvents()
    app.quit()

    log.info("CloudPulse exited with code %s", code)
    return code


if __name__ == "__main__":
    raise SystemExit(main())

