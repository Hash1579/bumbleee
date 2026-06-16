import sys
import os

# Add project root to path
sys.path.append("d:/Demo/beehive/bumblebee")

from core.code_syncer import sync_arduino_code
from core.topic_manager import TopicManager
from core.message_bus import MessageBus

bus = MessageBus()
tm = TopicManager(bus)
tm.add_topic("speak_arduinomega", "arduinomega", "subscriber", "long")
tm.add_topic("test_topic", "arduinomega", "subscriber", "long")

code = """
void setup() {
}
void loop() {
}
"""

new_code = sync_arduino_code(code, "arduinomega", tm)
with open("d:/Demo/beehive/bumblebee/test_sync_out.ino", "w") as f:
    f.write(new_code)
print("done")
