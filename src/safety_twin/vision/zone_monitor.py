"""Video person detection + 2D image-space zone-entry event logging.

This is a research prototype. A polygon drawn in image coordinates is NOT a
physical safety boundary and must not be used as a certified safety control.
"""
from __future__ import annotations
import argparse, csv, json
from pathlib import Path
import cv2
from ultralytics import YOLO

DEFAULT_ZONE = [[0.35, 0.35], [0.85, 0.35], [0.95, 0.95], [0.25, 0.95]]

from src.safety_twin.vision.geometry import point_in_polygon

def normalized_polygon(points, width, height):
    return [(int(x * width), int(y * height)) for x, y in points]

def run_video(video_path, output_path, events_path, model_name="yolo26n.pt",
              confidence=0.35, zone=None, machine_state="ACTIVE", frame_stride=1):
    video_path, output_path, events_path = map(Path, (video_path, output_path, events_path))
    output_path.parent.mkdir(parents=True, exist_ok=True)
    events_path.parent.mkdir(parents=True, exist_ok=True)
    zone = zone or DEFAULT_ZONE
    model = YOLO(model_name)  # pretrained COCO model; class 0 is person
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise ValueError(f"Could not open video: {video_path}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    width, height = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    writer = cv2.VideoWriter(str(output_path), cv2.VideoWriter_fourcc(*"mp4v"), fps,
                             (width, height))
    polygon = normalized_polygon(zone, width, height)
    events, frame_no, processed = [], 0, 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        frame_no += 1
        if frame_stride > 1 and frame_no % frame_stride:
            writer.write(frame)
            continue
        result = model.predict(frame, classes=[0], conf=confidence, verbose=False)[0]
        cv2.polylines(frame, [__import__("numpy").array(polygon)], True, (0, 165, 255), 2)
        for box in result.boxes:
            x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
            # Bottom-centre is a simple image-space proxy for the person's ground contact.
            foot = ((x1 + x2) // 2, y2)
            in_zone = point_in_polygon(foot, polygon)
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255) if in_zone else (0, 200, 0), 2)
            cv2.circle(frame, foot, 4, (255, 0, 0), -1)
            conf = float(box.conf[0])
            label = f"person {conf:.2f}" + (" | IN ZONE" if in_zone else "")
            cv2.putText(frame, label, (x1, max(20, y1-8)), cv2.FONT_HERSHEY_SIMPLEX,
                        0.55, (255,255,255), 2)
            if in_zone:
                events.append({
                    "frame": frame_no, "video_time_seconds": round(frame_no / fps, 3),
                    "event_type": "PERSON_IN_DEFINED_IMAGE_ZONE",
                    "person_confidence": round(conf, 4), "machine_state": machine_state,
                    "contextual_alert": machine_state.upper() == "ACTIVE",
                    "zone_definition": "normalized 2D polygon; illustrative only"
                })
        cv2.putText(frame, f"Research prototype | machine={machine_state}", (15, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,255,255), 2)
        writer.write(frame); processed += 1
    cap.release(); writer.release()
    fields = ["frame","video_time_seconds","event_type","person_confidence","machine_state",
              "contextual_alert","zone_definition"]
    with events_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(events)
    return {"frames_processed": processed, "events": len(events),
            "annotated_video": str(output_path), "event_csv": str(events_path)}

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--video", required=True)
    p.add_argument("--output", default="results/annotated/annotated.mp4")
    p.add_argument("--events", default="results/events/video_events.csv")
    p.add_argument("--model", default="yolo26n.pt")
    p.add_argument("--confidence", type=float, default=0.35)
    p.add_argument("--machine-state", choices=["ACTIVE","INACTIVE"], default="ACTIVE")
    p.add_argument("--frame-stride", type=int, default=1)
    a = p.parse_args()
    print(run_video(a.video, a.output, a.events, a.model, a.confidence,
                    machine_state=a.machine_state, frame_stride=a.frame_stride))
