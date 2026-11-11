"""Synthetic telemetry for a paper-production line (simulation only).

Every value is generated, not measured. Sensor/camera placement is a design
proposal; ranges are illustrative and not calibrated to any real plant.
"""
from __future__ import annotations

import math
import random
from datetime import datetime, timezone

STAGES = [
    {"id": "pulp", "name": "آماده‌سازی خمیر"},
    {"id": "headbox", "name": "هدباکس"},
    {"id": "wire", "name": "بخش سیم"},
    {"id": "press", "name": "پرس"},
    {"id": "dryer", "name": "خشک‌کن"},
    {"id": "calender", "name": "کلندر"},
    {"id": "reel", "name": "ریل"},
]

# id, stage, name, unit, base, amplitude, warn_low, warn_high
SENSORS = [
    ("S-PULP-CONS", "pulp", "غلظت خمیر", "%", 3.2, 0.15, 2.9, 3.5),
    ("S-HB-PRESS", "headbox", "فشار هدباکس", "kPa", 42.0, 1.5, 38.0, 46.0),
    ("S-WIRE-SPD", "wire", "سرعت ماشین", "m/min", 820.0, 6.0, 780.0, 860.0),
    ("S-WIRE-MOIST", "wire", "رطوبت ورق", "%", 78.0, 1.2, 74.0, 82.0),
    ("S-PRESS-NIP", "press", "فشار نیپ", "kN/m", 85.0, 3.0, 75.0, 95.0),
    ("S-DRY-TEMP", "dryer", "دمای سیلندر", "°C", 118.0, 2.5, 108.0, 128.0),
    ("S-DRY-STEAM", "dryer", "مصرف بخار", "t/h", 14.0, 0.8, 11.0, 17.0),
    ("S-CAL-THK", "calender", "ضخامت", "µm", 95.0, 1.0, 92.0, 98.0),
    ("S-REEL-MOIST", "reel", "رطوبت نهایی", "%", 6.5, 0.3, 5.5, 7.5),
    ("S-MOTOR-KW", "dryer", "توان موتور", "kW", 1850.0, 60.0, 1600.0, 2100.0),
]

CAMERAS = [
    ("C-WIRE", "wire", "دوربین تشکیل ورق"),
    ("C-DRY", "dryer", "دوربین خشک‌کن"),
    ("C-REEL", "reel", "دوربین ریل / عیب‌یابی سطح"),
]


def snapshot(now: datetime | None = None) -> dict:
    now = now or datetime.now(timezone.utc)
    t = now.timestamp()
    readings = []
    for i, (sid, stage, name, unit, base, amp, lo, hi) in enumerate(SENSORS):
        rng = random.Random(int(t // 2) * 100 + i)
        value = base + amp * math.sin(t / 40 + i) + rng.gauss(0, amp * 0.25)
        # S-DRY-TEMP slowly drifts to demonstrate an alert path
        if sid == "S-DRY-TEMP":
            value += 12 * max(0.0, math.sin(t / 150))
        status = "alarm" if value < lo or value > hi else "ok"
        readings.append({"id": sid, "stage": stage, "name": name, "unit": unit,
                         "value": round(value, 2), "low": lo, "high": hi, "status": status})
    cameras = []
    for i, (cid, stage, name) in enumerate(CAMERAS):
        rng = random.Random(int(t // 5) * 10 + i)
        defects = rng.choices([0, 1, 2], weights=[80, 15, 5])[0]
        cameras.append({"id": cid, "stage": stage, "name": name, "online": True,
                        "defects_detected": defects, "frame_rate_fps": 25})
    return {"synthetic": True, "generated_at": now.isoformat(),
            "line_id": "F1-PAPER-L1", "stages": STAGES, "sensors": readings, "cameras": cameras}
