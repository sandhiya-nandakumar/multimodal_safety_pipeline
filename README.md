<div align="center">

# 🛡️ Real-Time Video/Audio Multimodal Safety Pipeline

**A low-latency, edge-ready AI threat detection engine fusing computer vision and acoustic recognition to eliminate false positives.**

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110%2B-009688.svg)](https://fastapi.tiangolo.com/)
[![YOLOv8](https://img.shields.io/badge/YOLOv8-Ultralytics-00FFFF.svg)](https://docs.ultralytics.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

[Architecture](#-architecture) •
[Key Features](#-key-features) •
[Getting Started](#-getting-started) •
[WebSocket API](#-websocket-api) •
[Threat Matrix](#-threat-matrix)

</div>

---

## 📌 Overview

Single-sensor safety systems fail in real-world deployments. Security cameras miss threats due to blind spots, poor lighting, or physical obstructions, while audio sensors generate frequent false alarms from harmless ambient noises (e.g., dropped items).

This project resolves sensor limitations by implementing a **Cross-Modal Fusion Engine**. By continuously processing concurrent RTSP/WebRTC streams, it synchronizes spatial visual signals (**YOLOv8**) with temporal acoustic signatures (**YAMNet / Spectral Energy Analysis**) inside a 2.0-second sliding window—ensuring critical alerts are only triggered when cross-verified by both senses.

---

## 🏗 Architecture

```text
               ┌────────────────────────┐
               │    RTSP / WebRTC       │
               │   Dual Media Stream    │
               └───────────┬────────────┘
                           │
             ┌─────────────┴─────────────┐
             ▼                           ▼
  ┌─────────────────────┐     ┌─────────────────────┐
  │   Vision Worker     │     │    Audio Worker     │
  │  (OpenCV + YOLOv8)  │     │  (PyAudio + FFT)    │
  └──────────┬──────────┘     └──────────┬──────────┘
             │                           │
             │ Pushes Event Signals      │ Pushes Event Signals
             └─────────────┬─────────────┘
                           ▼
            ┌─────────────────────────────┐
            │ Multimodal Fusion Engine    │
            │ (Temporal Decay Window: 2s) │
            └──────────────┬──────────────┘
                           │
                           ▼
            ┌─────────────────────────────┐
            │  FastAPI WebSocket Server   │
            │  (Sub-200ms Threat Broadcast)│
            └─────────────────────────────┘
