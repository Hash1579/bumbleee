import sys
from PyQt6.QtWidgets import QApplication
from ui.add_device_dialog import AddDeviceDialog

app = QApplication(sys.argv)
dialog = AddDeviceDialog()
print("Dialog instantiated successfully")
