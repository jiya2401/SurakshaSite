# Project scope and evidence boundary

## Primary user-facing problem
Construction sites contain moving workers, vehicles and equipment. This project explores whether a camera-based monitoring prototype can flag a narrowly defined visual condition: a detected person whose estimated bottom-centre point lies inside a configured polygon in a fixed camera image.

## Why this first scope
It is implementable by a CSE student using pretrained person detection and a simple geometric test. It is narrower and more measurable than claiming general unsafe-behaviour understanding.

## Domain framing
OSHA's Construction Focus Four materials identify falls, caught-in/between, struck-by and electrocution hazards as key construction hazard categories. This prototype does NOT detect all four. The initial image-zone task is a limited proxy for a specific, manually configured monitored region.

## Evidence status
- Existing original repository: synthetic equipment-risk model + API/dashboard + Unity HTTP client.
- New starter code: pretrained person inference, 2D polygon point-in-zone check, synthetic telemetry generator, deterministic fusion rules, API, dashboard, tests.
- Not established: custom trained model, PPE classifier, fall detection, real sensor integration, physical distance measurement, deployment, field validation, 5G/MQTT performance.

## Evaluation design
Use video clips with permission and manually annotated ground truth. Split by clip/site, not random adjacent frames, to reduce leakage. Report object detection and event detection separately. Event metrics: precision, recall, F1, false positives per minute, event latency. Object metrics should use a properly labelled dataset and standard detection evaluation; do not infer mAP from event CSV alone.

## Safety boundary
Outputs are advisory research artifacts only. No control commands, emergency interlocks, PLC write access, or operational alarms. Never represent synthetic values as actual plant measurements.
