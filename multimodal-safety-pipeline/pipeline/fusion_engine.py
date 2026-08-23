import time
from dataclasses import dataclass, field
from typing import Dict, List

@dataclass
class EventSignal:
    modality: str
    label: str
    confidence: float
    timestamp: float = field(default_factory=time.time)

class MultimodalSafetyFusion:
    def __init__(self, time_window_seconds: float = 2.0, threat_threshold: float = 0.70):
        self.time_window = time_window_seconds
        self.threat_threshold = threat_threshold
        self.active_signals: List[EventSignal] = []

        self.matrix_rules = {
            ("person_fall", "scream"): 1.0,
            ("person_fall", "groan"): 0.85,
            ("weapon", "scream"): 1.0,
            ("unauthorized_entry", "glass_break"): 0.90,
        }

    def push_signal(self, modality: str, label: str, confidence: float):
        now = time.time()
        self.active_signals.append(
            EventSignal(modality, label, confidence, now)
        )
        self._prune_stale_signals(now)

    def _prune_stale_signals(self, current_time: float):
        self.active_signals = [
            s for s in self.active_signals
            if (current_time - s.timestamp) <= self.time_window
        ]

    def evaluate_threat(self) -> Dict:
        now = time.time()
        self._prune_stale_signals(now)

        vision_events = {
            s.label: s.confidence
            for s in self.active_signals
            if s.modality == "vision"
        }
        audio_events = {
            s.label: s.confidence
            for s in self.active_signals
            if s.modality == "audio"
        }

        max_score = 0.0
        primary_threat = "Normal Operation"
        cross_modal_match = False

        for (v_label, a_label), weight in self.matrix_rules.items():
            if v_label in vision_events and a_label in audio_events:
                v_conf = vision_events[v_label]
                a_conf = audio_events[a_label]

                denominator = v_conf + a_conf
                combined_conf = (
                    (2 * v_conf * a_conf) / denominator
                    if denominator > 0 else 0.0
                )
                score = combined_conf * weight

                if score > max_score:
                    max_score = score
                    primary_threat = (
                        f"CRITICAL HAZARD: "
                        f"{v_label.upper()} + {a_label.upper()} DETECTED"
                    )
                    cross_modal_match = True

        if not cross_modal_match:
            for label, conf in vision_events.items():
                if label == "weapon" and conf > 0.80:
                    score = conf * 0.75
                    if score > max_score:
                        max_score = score
                        primary_threat = f"WARNING (Vision Only): {label.upper()}"

            for label, conf in audio_events.items():
                if label == "scream" and conf > 0.85:
                    score = conf * 0.70
                    if score > max_score:
                        max_score = score
                        primary_threat = f"WARNING (Audio Only): {label.upper()}"

        return {
            "threat_score": round(max_score, 2),
            "status": primary_threat,
            "requires_action": max_score >= self.threat_threshold,
            "active_vision_events": list(vision_events.keys()),
            "active_audio_events": list(audio_events.keys()),
            "timestamp": now,
        }
