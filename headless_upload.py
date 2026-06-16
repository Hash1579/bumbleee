import sys
import os
from PyQt6.QtWidgets import QApplication
from control_station.cs1_upload_station import CS1UploadStation
from control_station.cs2_router import CS2Router
from core.message_bus import MessageBus
from services.serial_manager import SerialManager
from control_station.publisher_node import PublisherNode
from control_station.subscriber_node import SubscriberNode

def main():
    print("Starting headless upload...", flush=True)
    app = QApplication(sys.argv)
    bus = MessageBus()
    cs2 = CS2Router(bus)
    serial_manager = SerialManager(bus, cs2)
    cs1 = CS1UploadStation(cs2, serial_manager)

    device_id = "test_arduino"
    config_payload = {
        "id": device_id,
        "name": "my_arduino",
        "device_type": "arduino_uno",
        "connection_type": "serial",
        "port": "COM99",
        "baudrate": 9600,
        "adapter": "arduino-cli"
    }

    # Publisher for emitting requests
    pub = PublisherNode("headless_pub", "headless")
    cs2.register_publisher(pub)
    pub.add_topic("device/config/created")
    pub.add_topic(f"upload/{device_id}/request")

    print("Registering device via CS2...", flush=True)
    pub.publish("device/config/created", config_payload)
    # also via bus for CS2 internal states
    bus.publish("device/config/created", config_payload)

    # Write the code
    code = """void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
}
void loop() {
  digitalWrite(LED_BUILTIN, HIGH);
  delay(3000);
  digitalWrite(LED_BUILTIN, LOW);
  delay(3000);
}
"""
    file_path = os.path.abspath("Blink3/Blink3.ino")
    with open(file_path, "w") as f:
        f.write(code)

    def on_cs2_msg(topic, payload):
        if topic.endswith("progress"):
            print("Progress:", payload.get("message"), flush=True)
        elif topic.endswith("done"):
            print("Done:", payload.get("message"), flush=True)
            app.quit()
        elif topic.endswith("failed"):
            print("Failed:", payload.get("error"), flush=True)
            app.quit()

    sub = SubscriberNode("headless_sub", "headless", on_cs2_msg)
    cs2.register_subscriber(sub)
    cs2.subscribe_topic(sub, f"upload/{device_id}/progress")
    cs2.subscribe_topic(sub, f"upload/{device_id}/done")
    cs2.subscribe_topic(sub, f"upload/{device_id}/failed")

    print("Publishing upload request...", flush=True)
    pub.publish(f"upload/{device_id}/request", {
        "device_id": device_id,
        "name": "my_arduino",
        "file_path": file_path,
        "board_type": "arduino_uno",
        "port": "COM11",
        "adapter": "arduino-cli",
        "driver_path": None
    })

    print("Starting app loop...", flush=True)
    app.exec()

if __name__ == "__main__":
    main()
