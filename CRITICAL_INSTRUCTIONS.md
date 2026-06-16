# Critical Instructions

## Serial Communication Safety

### The "Flooding" Problem
When users write Arduino code, they may accidentally place `publish()` calls inside an unbounded, un-delayed `loop()`. For example, a user might write `publish("time", millis())` directly inside `loop()` without using a timing wrapper (like checking `millis() - last_time >= interval`).

Since Arduino microcontrollers run at 16 MHz or faster, they can execute an empty `loop()` thousands of times per millisecond. If a `publish()` call sits bare inside `loop()`, it will instantly fill the hardware TX buffer, causing the Arduino to stall waiting for UART hardware, while also completely flooding the host PC's Serial port and our `SerialWorker` thread.

### The Solution: 2ms Non-Blocking Rate Limit
To protect both the Arduino hardware stability and the PC application from being overwhelmed by infinite serial data, Bumblebee enforces a **2ms rate limit** at the C++ level. 

Inside the auto-generated boilerplate (synced via `core/code_syncer.py`), every overloaded `publish()` function has a non-blocking time check:

```cpp
unsigned long __lastPublishTime = 0;

void publish(const char* topic, long value) {
    if(!speakEnabled) return;
    
    unsigned long now = millis();
    if(now - __lastPublishTime < 2) return; // Drop messages faster than 500Hz
    __lastPublishTime = now;
    
    Serial.print(topic);
    Serial.print(" ");
    Serial.println(value);
}
```

This ensures that even if a user forgets to use proper timing control in their `loop()`, the board will physically never transmit `publish()` messages faster than 500 times per second (one every 2 milliseconds). Messages attempted during the 2ms cooldown window are simply ignored, preventing crashes without using `delay()`.

## Sequencer Recording Engine

### Non-Blocking Asynchronous Recording
When a user initiates a data recording session in the Lab Bench Sequencer, the underlying engine handles it asynchronously.
* ecord (t1, t2) : 15 samples or ecord (t1, t2) : 15s instantly spawns a background listener on the SequenceRuntime and **does not block** the script execution. 
* This allows the sequencer to trigger other hardware states (e.g. send[device] motor 255) while telemetry data is actively being recorded in the background.

### Barrier Synchronization (save_sheet)
To prevent the script from exiting or saving empty files before the background recording completes, the save_sheet "filename" command acts as a **synchronization barrier**. It checks _record_active and halts script execution until the target samples or target duration has been reached before dumping the collected dictionary rows to a CSV. 
