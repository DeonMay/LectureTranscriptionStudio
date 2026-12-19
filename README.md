# Lecture Transcription Studio v1.1
Windows desktop app using local OpenAI Whisper.

## Features
- CPU transcription, model selection, language auto-detection and translation to English.
- TXT, SRT, VTT, TSV and JSON exports.
- Optional FFmpeg silence removal; original source is never modified.
- Silence defaults: -35 dB threshold, 1.0 s minimum silence, 0.25 s retained tail/padding.
- Model weights are downloaded on first use and cached in %LOCALAPPDATA%\LectureTranscriptionStudio\models.

## Build
A push to main or manual workflow dispatch builds on a GitHub-hosted Windows 2022 runner:
1. Install Python 3.11, OpenAI Whisper, PyInstaller and FFmpeg.
2. Package app and dependencies.
3. Build Inno Setup installer.
4. Upload installer as workflow artifact.

The installer build is not a guarantee of successful execution on every Windows 10 configuration. Verify on the target laptop. The first model download needs internet; later transcription can run offline.

## Hardware guidance
For Intel i5-3210M / 8 GB RAM, begin with base. Use one job at a time. Small may be slower. Keep the laptop ventilated and plugged in.
