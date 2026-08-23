# 🛣️ RoadEye: AI Road-Hazard Detection Drone Built on Arduino UNO Q

[![Track: Physical AI Challenge India 2026](https://img.shields.io/badge/Track-Physical%20AI%20Challenge-blue)](https://github.com)
[![Board: Arduino UNO Q](https://img.shields.io/badge/Board-Arduino%20UNO%20Q-teal)](https://github.com)
[![Status: Open Source](https://img.shields.io/badge/Status-Open--Source-brightgreen)](https://github.com)

**Team:** [Your Team Name]
**Track:** Arduino Physical AI Challenge India 2026 (Robu.in × Arduino)
**Board:** Arduino UNO Q (Qualcomm® Dragonwing™ QRB2210 + STM32U585)
**Project Status:** Open-source hardware + software framework

---

## 📌 Project Overview

**RoadEye** is a quadcopter drone that turns the Arduino UNO Q into an
airborne road-inspection unit. Instead of municipal staff manually walking
every street, the drone flies a route, streams live video into an on-device
AI model, and outputs a geotagged report of every **pothole**, **open/
damaged manhole**, and **garbage pile** it finds along the way.

The project leans on the UNO Q's **dual-brain architecture**, splitting
time-critical control and on-device AI across its two processors on a
single board:

1. **STM32U585 Microcontroller (MCU):** Runs the deterministic, real-time
   side of the system over Zephyr RTOS — triggering the buzzer/LED alert
   the instant a hazard is confirmed, and handling other time-sensitive I/O.
2. **Qualcomm® Dragonwing™ QRB2210 (MPU):** Runs Debian Linux, capturing
   live camera frames and running a **FOMO** (Faster Objects, More Objects)
   object-detection model — trained in **Edge Impulse Studio** — to classify
   each frame in real time, inside an Arduino App Lab workflow.

---

## 🛠️ Hardware Architecture & Components

- **Flight Core:** Arduino UNO Q, mounted on a 450mm quadcopter frame.
- **Propulsion:** 4× brushless motors (2212, 920KV) + 4× 30A ESCs + 1045
  propellers, powered by a 3S 2200mAh LiPo.
- **Vision System:** 5MP wide-angle camera on a 2-axis gimbal, connected to
  the UNO Q for on-device FOMO inference.
- **Navigation:** u-blox NEO-6M GPS module for geotagging every detection.
- **Alerting:** Buzzer + status LED, driven by the STM32U585 (MCU) side the
  instant a hazard is confirmed.
- **Control Link:** FlySky FS-i6X transmitter/receiver.
- **Storage:** microSD card for onboard hazard logging.

See the full Bill of Materials in the project report for the complete list.

---

## 🤖 Model

- **Algorithm:** FOMO (Faster Objects, More Objects) — chosen for real-time
  inference speed on constrained edge hardware.
- **Classes:** `pothole`, `manhole`, `garbage`.
- **Training platform:** Edge Impulse Studio.
- **Accuracy:** _add your Edge Impulse testing accuracy/F1 score here._
- **Deployment target:** Linux (AARCH64) `.eim` build, run on the UNO Q's
  MPU via the `edge_impulse_linux` Python SDK.

---

## 📹 Media & Video Demonstration

▶️ _Add a link to your demo video here once recorded._

---

## 📁 Repository Structure

```
pothole-manhole-garbage-drone/
├── firmware/
│   └── drone_detector/
│       └── drone_detector.ino   # MCU (STM32U585) side — alert firmware
├── app/
│   ├── detect.py                # MPU (Linux) side — FOMO inference loop
│   ├── gps_logger.py            # GPS read + geotagging helper
│   ├── alert_bridge.py          # sends alert triggers to the MCU side
│   └── requirements.txt
├── models/
│   └── README.md                # where to place the exported .eim model
├── data/
│   └── README.md                # dataset notes
├── LICENSE
└── README.md
```

---

## 💻 Quick Start & Software Setup

### 1. Detection alert firmware (MCU side)

1. Open `firmware/drone_detector/drone_detector.ino` in the **Arduino IDE**
   or **Arduino App Lab**.
2. Select your **Arduino UNO Q** board target.
3. Flash the sketch — it listens for `HAZARD:<class>:<confidence>` messages
   from the MPU side and drives the buzzer/LED in real time.

### 2. AI detection app (MPU side)

1. Export your trained model from Edge Impulse Studio: **Deployment →
   Linux (AARCH64)**, download the `.eim` file into `models/`, then
   `chmod +x models/hazard_fomo.eim`.
2. `cd app && pip install -r requirements.txt`
3. `python detect.py --model ../models/hazard_fomo.eim`

This starts the FOMO inference loop, geotagging every confirmed detection
and forwarding alerts to the MCU side.

---

## 💡 Key Engineering Challenges

1. **Real-time inference on constrained compute:** Kept per-frame latency
   low enough for a moving drone by choosing FOMO over a full object
   detector — it's built for exactly this class of edge hardware.
2. **Camera vibration & motion blur:** Propeller vibration hurt small-object
   detection, addressed with vibration-dampening mounts for the camera/
   gimbal.
3. **GPS lock under tree cover / near buildings:** Maintaining accurate
   geotagging required tuning GPS read timing and fallback handling in
   `gps_logger.py`.
4. **MPU ↔ MCU alert handoff:** Hazard detections happen on the Linux
   (MPU) side but the buzzer/LED must fire in real time on the MCU side —
   solved with a simple serial protocol (`alert_bridge.py` ↔
   `drone_detector.ino`) rather than a blocking call.
5. **Payload vs. flight time:** Balancing the added weight and power draw
   of the camera, gimbal, and compute module against usable flight time
   required careful battery and component selection.

---

## 📊 Current Capabilities & Roadmap

- [x] On-device FOMO detection (pothole / manhole / garbage)
- [x] GPS geotagging of confirmed detections
- [x] Real-time buzzer/LED alert via MCU ↔ MPU bridge
- [x] Onboard CSV hazard logging
- [ ] Autonomous waypoint-based flight *(planned)*
- [ ] Live municipal dashboard integration *(planned)*
- [ ] Thermal/low-light camera for night surveys *(planned)*
- [ ] Additional hazard classes — road cracks, waterlogging *(planned)*

---

## 🌐 Open-Source Impact

RoadEye is released as an open-source framework — firmware, AI application
code, and documentation — so other teams can build on it for municipal
road-hazard monitoring without starting from scratch.

---

## 🙏 Credits & Acknowledgments

Built on the **Arduino UNO Q** platform and the **Edge Impulse** FOMO
training pipeline. Add any individual/team acknowledgments here.

---

## ⚠️ Disclaimer

*This is an experimental, educational project developed for a hackathon/
competition submission. Unmanned Aerial Vehicles (UAVs) can cause physical
injury or property damage if mishandled. This framework is provided
**"AS IS"**, without warranty of any kind. Operate experimental hardware at
your own risk, follow local drone/aviation regulations, and observe strict
safety protocols during testing and flight.*
