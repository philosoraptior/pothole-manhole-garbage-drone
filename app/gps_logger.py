"""
gps_logger.py
-------------
Reads coordinates from a GPS module (e.g. NEO-6M over UART/serial) connected
to the Arduino UNO Q.
"""

import serial
import pynmea2


class GPSLogger:
    def __init__(self, port: str = "/dev/ttyAMA0", baudrate: int = 9600):
        try:
            self._serial = serial.Serial(port, baudrate, timeout=1)
        except Exception as exc:
            print(f"gps_logger: could not open {port} ({exc}); using dummy coordinates")
            self._serial = None

    def read_position(self):
        """Returns (latitude, longitude) as floats, or (None, None) if unavailable."""
        if self._serial is None:
            return None, None

        for _ in range(10):  # try a few lines in case of partial reads
            try:
                line = self._serial.readline().decode("ascii", errors="ignore").strip()
            except Exception:
                continue

            if line.startswith("$GPGGA") or line.startswith("$GNGGA"):
                try:
                    msg = pynmea2.parse(line)
                    return msg.latitude, msg.longitude
                except pynmea2.ParseError:
                    continue

        return None, None
