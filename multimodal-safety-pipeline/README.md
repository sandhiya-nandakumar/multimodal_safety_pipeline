# Multimodal Safety Pipeline Fusion Engine

A real-time multimodal safety pipeline that processes camera and microphone signals concurrently and combines them using a temporal cross-modal fusion engine.

## Architecture

Camera -> YOLOv8 -> Vision Worker --+
                                    |
                                    v
                              Fusion Engine
                                    |
                                    v
Microphone -> Audio Worker --------+--> FastAPI WebSocket

## Features

- YOLOv8-based vision processing
- Audio RMS + FFT event detection
- 2-second temporal event window
- Cross-modal threat rules
- Harmonic-mean confidence fusion
- FastAPI health endpoint
- Real-time WebSocket threat stream
- Background worker threads

## Installation

### Ubuntu/Debian

Install PortAudio before PyAudio:

    sudo apt-get update
    sudo apt-get install portaudio19-dev python3-dev

Then:

    pip install -r requirements.txt

### macOS

Install PortAudio:

    brew install portaudio

Then:

    pip install -r requirements.txt

## Run

    python main.py

The server runs at:

    http://localhost:8000

Health check:

    http://localhost:8000/health

WebSocket:

    ws://localhost:8000/ws/threat-stream

## Notes

The supplied audio implementation uses PyAudio + NumPy FFT rules. It does not directly run YAMNet or Librosa inference.

The standard YOLOv8 COCO model includes `scissors`, but not a dedicated `knife` class. For reliable knife/weapon detection, use an appropriate custom-trained model.

Use this project only in environments where camera and microphone monitoring is authorized.
