"""
alert_bridge.py
----------------
Sends hazard-alert messages from the MPU (Linux/Python) side to the MCU
(STM32U585 / drone_detector.ino) side over the UNO Q's internal serial link,
so the buzzer/LED can be triggered in real time.
"""

import serial


class AlertBridge:
    def __init__(self, port: str = "/dev/ttyACM0", baudrate: int = 115200):
        try:
            self._serial = serial.Serial(port, baudrate, timeout=1)
        except Exception as exc:
            print(f"alert_bridge: could not open {port} ({exc}); alerts will only be printed")
            self._serial = None

    def trigger(self, hazard_class: str, confidence: float):
        message = f"HAZARD:{hazard_class}:{confidence:.2f}\n"
        print(f"[ALERT] {hazard_class} ({confidence:.2f})")
        if self._serial is not None:
            self._serial.write(message.encode("ascii"))
