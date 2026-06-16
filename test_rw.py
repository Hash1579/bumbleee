import sys
from PyQt6.QtWidgets import QApplication
from core.message_bus import MessageBus
from control_station.cs2_router import CS2Router
from ui.right_workspace import RightWorkspace
from ui.device_config import DeviceConfig
from core.topic_registry import T

app = QApplication(sys.argv)
bus = MessageBus()
cs2 = CS2Router(bus)
workspace = RightWorkspace(bus, cs2)

# Simulate adding a device
config = DeviceConfig(name="test_arduino", device_type="arduino_uno", port="COM11")
cs2._bus.publish(T.DEVICE_CONFIG_CREATED, config.to_dict())

# Let event loop process
app.processEvents()

print(f"Device configs: {workspace._device_configs}")
print(f"Active ID: {workspace._active_id}")
print(f"Current widget in stack: {workspace._editor_stack.currentWidget()}")
