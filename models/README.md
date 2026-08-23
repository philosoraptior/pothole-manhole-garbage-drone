# Models

Place your exported Edge Impulse model here, e.g.:

```
hazard_fomo.eim
```

**Training pipeline:** the detection model was trained in Edge Impulse
Studio using **FOMO** (Faster Objects, More Objects) on three classes —
`pothole`, `manhole`, `garbage` — which is well suited to running in real
time on the UNO Q's MPU.

**Getting the model file:**
1. In Edge Impulse Studio, go to **Deployment**.
2. Choose **Linux (AARCH64)** as the target (matches the UNO Q's Dragonwing
   QRB2210 MPU running Debian Linux).
3. Build and download the `.eim` file, place it in this folder, and mark it
   executable: `chmod +x hazard_fomo.eim`.
4. Run it with `python app/detect.py --model models/hazard_fomo.eim`.

Large model files are excluded from git by default — see `.gitignore`.
Use [Git LFS](https://git-lfs.com/) or a GitHub release asset if you need
to version the `.eim` file itself.
