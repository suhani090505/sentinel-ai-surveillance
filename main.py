from ultralytics import YOLO
import cv2
import numpy as np
import csv
import os
from datetime import datetime

# ── CONFIG ──────────────────────────────────────────────
MODEL_PATH = "models/best.pt"
os.makedirs("alerts", exist_ok=True)
ALERT_LOG  = "alerts/alert_log.csv"

THREAT_SCORES = {
    "person": 10,
    "person_masked": 25,
    "car": 10,
    "motorcycle": 10,
    "truck": 15,
    "van": 15,
    "weapon": 50,
    "backpack": 10,
    "bag": 10,
    "suspicious_package": 40,
    "ladder": 30,
    "unknown_object": 20,
}

# ── STATE ────────────────────────────────────────────────
zones        = []
current_zone = []
drawing_zone = False
alerts       = []
model        = YOLO(MODEL_PATH)

# ── MOUSE CALLBACK ───────────────────────────────────────
def mouse_click(event, x, y, flags, param):
    global current_zone, drawing_zone
    if drawing_zone:
        if event == cv2.EVENT_LBUTTONDOWN:
            current_zone.append((x, y))
        elif event == cv2.EVENT_RBUTTONDOWN and len(current_zone) >= 3:
            zones.append(np.array(current_zone, dtype=np.int32))
            current_zone = []
            drawing_zone = False
            print(f"✅ Zone saved! Total zones: {len(zones)}")

# ── HELPERS ──────────────────────────────────────────────
def get_threat_level(score):
    if score >= 80: return "CRITICAL", (0, 0, 255)
    if score >= 50: return "HIGH",     (0, 69, 255)
    if score >= 25: return "MEDIUM",   (0, 165, 255)
    return                 "LOW",      (0, 255, 0)

def in_any_zone(cx, cy):
    for zone in zones:
        if cv2.pointPolygonTest(zone, (cx, cy), False) >= 0:
            return True
    return False

def log_alert(label, confidence, zone_breach):
    with open(ALERT_LOG, "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            label,
            f"{confidence:.2f}",
            "ZONE BREACH" if zone_breach else "DETECTION"
        ])

def draw_threat_bar(frame, score):
    h, w   = frame.shape[:2]
    bx, by = 20, h - 60
    bw, bh = 300, 25
    level, color = get_threat_level(score)

    cv2.rectangle(frame, (bx, by), (bx+bw, by+bh), (50,50,50), -1)
    fill = int(min(score, 100) / 100 * bw)
    cv2.rectangle(frame, (bx, by), (bx+fill, by+bh), color, -1)
    cv2.rectangle(frame, (bx, by), (bx+bw, by+bh), (200,200,200), 1)
    cv2.putText(frame, f"THREAT: {level}  [{score} pts]",
                (bx, by-8), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

def draw_alert_log(frame, alert_list):
    cv2.putText(frame, "-- ALERT LOG --",
                (frame.shape[1]-230, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.55, (200,200,200), 1)
    for i, msg in enumerate(alert_list[-6:]):
        cv2.putText(frame, msg,
                    (frame.shape[1]-230, 55 + i*22),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0,220,255), 1)

def draw_zones(frame):
    for zone in zones:
        overlay = frame.copy()
        cv2.fillPoly(overlay, [zone], (0, 0, 255))
        cv2.addWeighted(overlay, 0.15, frame, 0.85, 0, frame)
        cv2.polylines(frame, [zone], True, (0, 0, 255), 2)
    if current_zone:
        for pt in current_zone:
            cv2.circle(frame, pt, 5, (0,255,255), -1)
        if len(current_zone) > 1:
            cv2.polylines(frame,
                          [np.array(current_zone)],
                          False, (0,255,255), 1)

# ── MAIN ─────────────────────────────────────────────────
cap = cv2.VideoCapture(0)
cv2.namedWindow("SENTINEL-AI")
cv2.setMouseCallback("SENTINEL-AI", mouse_click)

print("="*40)
print("  SENTINEL-AI  |  Surveillance System")
print("="*40)
print("  Z           → Draw restricted zone")
print("  Right-click → Finish zone (3+ points)")
print("  C           → Clear all zones")
print("  Q           → Quit")
print("="*40)

while True:
    ret, frame = cap.read()
    if not ret:
        print("❌ Camera not found!")
        break

    results = model(frame, conf=0.4, verbose=False)
    threat_score = 0

    for result in results:
        for box in result.boxes:
            cls_id     = int(box.cls[0])
            label      = model.names[cls_id]
            confidence = float(box.conf[0])
            x1,y1,x2,y2 = map(int, box.xyxy[0])
            cx, cy     = (x1+x2)//2, (y1+y2)//2

            zone_breach  = in_any_zone(cx, cy)
            color        = (0, 0, 255) if zone_breach else (0, 255, 0)
            threat_score += THREAT_SCORES.get(label, 10)

            # Bounding box + label
            cv2.rectangle(frame, (x1,y1), (x2,y2), color, 2)
            tag = f"{label} {confidence:.0%}"
            if zone_breach:
                tag += "  ⚠ BREACH"
            cv2.putText(frame, tag, (x1, y1-8),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.55, color, 2)

            # Log alert
            if zone_breach:
                ts  = datetime.now().strftime("%H:%M:%S")
                alerts.append(f"{ts} BREACH:{label}")
                log_alert(label, confidence, True)
            elif THREAT_SCORES.get(label, 0) >= 40:
                ts  = datetime.now().strftime("%H:%M:%S")
                alerts.append(f"{ts} DETECT:{label} {confidence:.0%}")
                log_alert(label, confidence, False)

    draw_zones(frame)
    draw_threat_bar(frame, threat_score)
    draw_alert_log(frame, alerts)

    # Top status bar
    cv2.putText(frame,
                f"SENTINEL-AI  |  {datetime.now().strftime('%H:%M:%S')}  |  Zones: {len(zones)}",
                (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (200,200,200), 1)

    if drawing_zone:
        cv2.putText(frame,
                    "DRAWING ZONE — Left-click: add point | Right-click: finish",
                    (10, frame.shape[0]-80),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0,255,255), 1)

    cv2.imshow("SENTINEL-AI", frame)

    key = cv2.waitKey(1) & 0xFF
    if key == ord('q'):
        break
    elif key == ord('z'):
        drawing_zone = True
        current_zone = []
        print("🔴 Zone drawing ON — left-click points, right-click to finish")
    elif key == ord('c'):
        zones.clear()
        print("🗑️  All zones cleared")

cap.release()
cv2.destroyAllWindows()
print("👋 SENTINEL-AI closed.")