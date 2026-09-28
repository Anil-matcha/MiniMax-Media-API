"""Submit and poll representative MiniMax media endpoints through Muapi."""

import os
import sys
import time

import requests

BASE = "https://api.muapi.ai/api/v1"
JOBS = {
    "hailuo": (
        "minimax-hailuo-2.3-pro-t2v",
        {"prompt": "A cinematic train crossing a bridge at blue hour"},
    ),
    "h3-max": (
        "minimax-h3-max-text-to-video",
        {
            "prompt": "A cinematic tracking shot of a silver car driving through a rain-soaked city at night",
            "aspect_ratio": "16:9",
            "resolution": "1080p",
            "duration": 6,
        },
    ),
    "speech": (
        "minimax-speech-2.6-hd",
        {"prompt": "Welcome to the show.", "voice_id": "English_Graceful_Lady"},
    ),
    "music": (
        "minimax-music-3.0",
        {
            "prompt": "Warm acoustic folk song about a road trip at sunrise",
            "lyrics": "[Verse]\\nDriving through the golden light\\nThe open road feels right",
        },
    ),
}
TERMINAL = {"completed", "succeeded", "success", "failed", "error", "cancelled"}


def main():
    api_key = os.environ.get("MUAPI_API_KEY")
    if not api_key:
        raise SystemExit("Set MUAPI_API_KEY in your environment first.")
    if len(sys.argv) != 2 or sys.argv[1] not in JOBS:
        raise SystemExit("Usage: python examples/submit.py {hailuo|h3-max|speech|music}")

    endpoint, payload = JOBS[sys.argv[1]]
    headers = {"x-api-key": api_key, "Content-Type": "application/json"}
    response = requests.post(f"{BASE}/{endpoint}", headers=headers, json=payload, timeout=60)
    response.raise_for_status()
    job = response.json()
    request_id = job.get("request_id")
    if not request_id:
        print(job)
        return

    print(f"Submitted request_id={request_id}")
    while True:
        result = requests.get(
            f"{BASE}/predictions/{request_id}/result", headers=headers, timeout=60
        )
        result.raise_for_status()
        data = result.json()
        status = str(data.get("status", "")).lower()
        print(data)
        if status in TERMINAL:
            break
        time.sleep(3)


if __name__ == "__main__":
    main()
