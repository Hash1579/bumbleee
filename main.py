"""
main.py
Bumblebee — Hardware Middleware Studio
Application entry point. Wires all components in correct dependency order.
"""

import sys
from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import QApplication

from control_station.cs1_upload_station import CS1UploadStation
from control_station.cs2_router import CS2Router
from core.coordinator import Coordinator
from core.message_bus import MessageBus
from core.state_manager import StateManager
from core.topic_manager import TopicManager
from services.device_manager import DeviceManager
from services.serial_manager import SerialManager
from snippet_engine.snippet_engine import SnippetEngine
from services.logging_service import LoggingService
from ui.main_window import MainWindow


def load_stylesheet(app: QApplication) -> None:
    qss_path = Path(__file__).parent / "styles" / "dark_theme.qss"
    if qss_path.exists():
        app.setStyleSheet(qss_path.read_text(encoding="utf-8"))
    else:
        print(f"[Bumblebee] stylesheet not found at {qss_path}")


def main() -> int:
    # High-DPI support (Windows)
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    app = QApplication(sys.argv)
    app.setApplicationName("Bumblebee")
    app.setApplicationVersion("0.1.0")
    app.setOrganizationName("Bumblebee")
    app.setFont(QFont("Segoe UI", 10))

    load_stylesheet(app)

    # ── Layer 1: Infrastructure ───────────────────────────────────────────
    bus = MessageBus()
    cs2 = CS2Router(bus)

    # ── Layer 2: Services ─────────────────────────────────────────────────
    device_manager = DeviceManager(bus)
    serial_manager = SerialManager(bus, cs2)   # QObject — needs app to exist

    # ── Layer 3: Control Stations ─────────────────────────────────────────
    cs1 = CS1UploadStation(cs2, serial_manager)

    # ── Layer 4: Snippet Engine ───────────────────────────────────────────
    snippet_engine = SnippetEngine(cs2)

    # ── Layer 5: State Manager & Topic Manager ────────────────────────────
    state_manager = StateManager(bus)
    topic_manager = TopicManager(bus, state_manager)
    logging_service = LoggingService(bus, cs2)

    # ── Layer 6: Coordinator ──────────────────────────────────────────────
    coordinator = Coordinator(
        bus            = bus,
        cs2            = cs2,
        cs1            = cs1,
        device_manager = device_manager,
        serial_manager = serial_manager,
        state_manager  = state_manager,
        snippet_engine = snippet_engine,
        logging_service = logging_service,
    )

    # ── Layer 7: Main Window (all 5 blocks) ───────────────────────────────
    window = MainWindow(
        bus            = bus,
        cs2            = cs2,
        state_manager  = state_manager,
        snippet_engine = snippet_engine,
        topic_manager  = topic_manager,
    )
    window.show()

    # ── Wire Coordinator to RightWorkspace for firmware flush on save ────
    coordinator.set_right_workspace(window.right_workspace)

    # ── Post-show diagnostics + brick restore ─────────────────────────────
    coordinator.setup_arduino_cli()
    coordinator.load_last_brick()

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
