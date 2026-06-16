# Bumblebee — Setup Guide
## Block 1 + Block 2 + CS1 Prototype

---

## Prerequisites

- Windows 10 or 11 (64-bit)
- Python 3.11 or 3.12 — https://www.python.org/downloads/
  - During install: check **"Add Python to PATH"**
- Git (optional but recommended) — https://git-scm.com

---

## Step 1 — Clone or Create Project Folder

```
mkdir bumblebee
cd bumblebee
```

Or clone if you have a repo:
```
git clone <your-repo-url>
cd bumblebee
```

---

## Step 2 — Create Virtual Environment

```
python -m venv venv
venv\Scripts\activate
```

Your prompt should now show `(venv)`.

---

## Step 3 — Install Python Dependencies

```
pip install PyQt6 pyserial esptool
```

Verify:
```
python -c "import PyQt6; print('PyQt6 OK')"
python -c "import serial; print('pyserial OK')"
python -c "import esptool; print('esptool OK')"
```

---

## Step 4 — Install arduino-cli

arduino-cli handles compile + upload for both Arduino and ESP32.

### Option A: Download binary (recommended)

1. Go to: https://arduino.github.io/arduino-cli/latest/installation/
2. Download `arduino-cli_latest_Windows_64bit.zip`
3. Extract `arduino-cli.exe` into:
   ```
   bumblebee/tools/arduino-cli/arduino-cli.exe
   ```

### Option B: Install via winget
```
winget install ArduinoSA.CLI
```
Then copy or symlink the binary to `tools/arduino-cli/arduino-cli.exe`.

Verify:
```
tools\arduino-cli\arduino-cli.exe version
```

---

## Step 5 — Install Board Cores via arduino-cli

These are one-time installs. Run from the `bumblebee` folder:

### For Arduino Uno / Mega:
```
tools\arduino-cli\arduino-cli.exe core update-index
tools\arduino-cli\arduino-cli.exe core install arduino:avr
```

### For ESP32:
```
tools\arduino-cli\arduino-cli.exe core update-index --additional-urls https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json
tools\arduino-cli\arduino-cli.exe core install esp32:esp32 --additional-urls https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json
```

Verify installed cores:
```
tools\arduino-cli\arduino-cli.exe core list
```

Expected output:
```
ID            Installed  Latest
arduino:avr   1.8.6      1.8.6
esp32:esp32   2.0.14     2.0.14
```

---

## Step 6 — Verify Project Structure

After setup your project folder should look like:

```
bumblebee/
├── main.py
├── core/
│   ├── __init__.py
│   ├── message_bus.py
│   ├── topic_registry.py
│   ├── coordinator.py
│   └── state_manager.py
├── control_station/
│   ├── __init__.py
│   ├── publisher_node.py
│   ├── subscriber_node.py
│   ├── cs2_router.py
│   └── cs1_upload_station.py
├── services/
│   ├── __init__.py
│   ├── device_manager.py
│   ├── serial_manager.py
│   └── adapter_loader.py
├── adapters/
│   ├── __init__.py
│   ├── base_adapter.py
│   ├── arduino/
│   │   ├── __init__.py
│   │   ├── adapter.py
│   │   └── config.json
│   └── esp32/
│       ├── __init__.py
│       ├── adapter.py
│       └── config.json
├── workers/
│   ├── __init__.py
│   ├── serial_worker.py
│   ├── upload_worker.py
│   └── port_scan_worker.py
├── ui/
│   ├── __init__.py
│   ├── device_config.py
│   ├── main_window.py
│   ├── left_panel.py
│   ├── device_block.py
│   ├── add_device_dialog.py
│   ├── right_workspace.py
│   └── code_editor_block.py
├── styles/
│   └── dark_theme.qss
├── bricks/               ← created automatically on first save
└── tools/
    └── arduino-cli/
        └── arduino-cli.exe
```

---

## Step 7 — Run Bumblebee

```
cd bumblebee
venv\Scripts\activate
python main.py
```

---

## Step 8 — First Use: Add a Device

1. In the Left Panel, click **[ + Add New Device ]**
2. Step 1 — Enter device name: `my_esp32` or `my_arduino`
3. Step 2 — Select device type: ESP32 or Arduino Uno
4. Step 3 — Select adapter: `arduino-cli`
5. Step 4 — Select connection: Serial Port
   - Click **[ ↻ Refresh ]** to scan COM ports
   - Select your device's COM port
   - Set baud rate: `115200` (ESP32) or `9600` (Arduino Uno)
6. Click **[ ✓ Done ]**

---

## Step 9 — Write and Upload Firmware

1. Device card appears in Left Panel — status dot is **grey** (disconnected)
2. Click the device in the Right Workspace device selector
3. Write your firmware in the code editor
4. Click **[ → Upload ]**
5. Upload progress appears in the editor top bar
6. On success: status dot turns **green**

---

## Troubleshooting

### "arduino-cli not found"
- Confirm `tools/arduino-cli/arduino-cli.exe` exists
- Run `tools\arduino-cli\arduino-cli.exe version` from project root

### "Board not found" during upload
- Run `tools\arduino-cli\arduino-cli.exe board list` with device plugged in
- Confirm correct FQBN in `adapters/arduino/config.json` or `adapters/esp32/config.json`

### COM port not appearing
- Check Device Manager → Ports (COM & LPT)
- Install CH340 driver for cheap Arduino clones: https://www.wch-ic.com/downloads/CH341SER_EXE.html
- Install CP2102 driver for some ESP32 boards: https://www.silabs.com/developers/usb-to-uart-bridge-vcp-drivers

### ESP32 upload fails with "Failed to connect"
- Hold BOOT button on ESP32 during upload start
- Some boards require manual BOOT hold — this is a hardware issue, not Bumblebee

### PyQt6 import error
- Confirm venv is activated: `venv\Scripts\activate`
- Reinstall: `pip install PyQt6 --force-reinstall`
