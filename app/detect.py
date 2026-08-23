"""
detect.py
---------
Runs on the MPU (Linux/Debian) side of the Arduino UNO Q.

Model: trained in Edge Impulse Studio using FOMO (Faster Objects, More
Objects) on three classes — pothole, manhole, garbage — and exported as a
Linux (AARCH64) .eim model for on-device inference via the Edge Impulse
Linux Python SDK.

Responsibilities:
  - Capture live video frames from the onboard camera (handled internally
    by ImageImpulseRunner.classifier()).
  - Run the FOMO model on each frame and get back object centroids
    (returned as small fixed-size "bounding_boxes").
  - Geotag confirmed detections using gps_logger.py.
  - Forward alert triggers to the MCU side via alert_bridge.py.

Setup (once, on the UNO Q's Linux side):
  pip install -r requirements.txt
  # Get the .eim model from Edge Impulse Studio > Deployment > Linux (AARCH64)
  # then: chmod +x hazard_fomo.eim

Usage:
  python detect.py --model ../models/hazard_fomo.eim --camera 0
"""

import argparse
import csv
import time
from pathlib import Path

from edge_impulse_linux.image import ImageImpulseRunner

from gps_logger import GPSLogger
from alert_bridge import AlertBridge

CONFIDENCE_THRESHOLD = 0.5
LOG_PATH = Path("hazard_log.csv")


def setup_log():
    """creates the hazard log file with headers if it doesn't exist yet."""
    if not LOG_PATH.exists():
        with open(LOG_PATH, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(
                ["timestamp", "class", "confidence", "x", "y", "width", "height", "lat", "lon"]
            )


def log_geo_tag(gps: GPSLogger, bbox: dict):
    """reads the current GPS coordinate + timestamp and appends the detection to the log."""
    lat, lon = gps.read_position()
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_PATH, "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(
            [timestamp, bbox["label"], bbox["value"], bbox["x"], bbox["y"],
             bbox["width"], bbox["height"], lat, lon]
        )
    return timestamp, lat, lon


def detect_hazard(bboxes: list):
    """filters the FOMO output down to detections above the confidence threshold."""
    return [bb for bb in bboxes if bb["value"] >= CONFIDENCE_THRESHOLD]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--model", required=True,
        help="Path to the exported Edge Impulse FOMO model (.eim, Linux AARCH64 build)",
    )
    parser.add_argument("--camera", default="0", help="Camera index or video device path")
    args = parser.parse_args()

    setup_log()
    gps = GPSLogger()
    alert = AlertBridge()

    with ImageImpulseRunner(args.model) as runner:
        # setup() equivalent — loads the FOMO model and reads its labels
        model_info = runner.init()
        labels = model_info["model_parameters"]["labels"]
        print(f"detect.py: FOMO model loaded. Classes: {labels}")
        print("detect.py: running. Press Ctrl+C to stop.")

        try:
            # main execution loop — classifier() handles frame capture internally
            for res, _img in runner.classifier(args.camera):
                bboxes = res["result"].get("bounding_boxes", [])
                for det in detect_hazard(bboxes):
                    log_geo_tag(gps, det)
                    alert.trigger(det["label"], det["value"])
        except KeyboardInterrupt:
            print("\nShutting down.")


if __name__ == "__main__":
    main()
