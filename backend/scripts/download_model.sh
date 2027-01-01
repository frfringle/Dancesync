#!/usr/bin/env bash
set -euo pipefail
mkdir -p backend/models
curl -L -o backend/models/pose_landmarker_full.task https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_full/float16/latest/pose_landmarker_full.task
