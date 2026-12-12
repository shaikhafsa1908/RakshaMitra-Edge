# Snapdragon / Qualcomm status

Project owner: **HAFSA SHAIK**. Honest status of each stage. Nothing below the "Implemented" line has been run on Snapdragon hardware.

| Stage | Status |
|---|---|
| Designed for Snapdragon | Yes. Architecture, provider interface and config target Snapdragon-powered Windows PCs |
| Integration implemented | **Partly.** A client for a local GenieX server exists and is unit-tested with a fake HTTP server |
| Runtime installed | Not tested. The app only detects whether a GenieX server answers on loopback |
| Model loaded | Not tested. The app only checks whether the configured model id is listed by the server |
| NPU execution verified | **Pending Snapdragon verification.** The app cannot observe the NPU; it never claims it |
| Benchmark measured | **Not measured.** The UI shows latency only for a request that actually ran |

## What was checked in Qualcomm's public documentation (read during the build; re-check before the competition)
- **GenieX** is Qualcomm's on-device generative-AI runtime, marked *developer preview*. It lists Windows ARM64 (Snapdragon X series), a CLI, a
  Python API (`pip install geniex`) and an OpenAI-compatible local server (`geniex serve`, default `http://127.0.0.1:18181/v1`).
  Pre-compiled models from Qualcomm AI Hub are pulled with e.g. `geniex pull ai-hub-models/Qwen3-4B-Instruct-2507`.
- **Qualcomm AI Hub** lists *Qwen3-4B-Instruct-2507* for Snapdragon X Elite, X Plus and X2 Elite, with GenieX as the runtime and an Apache-2.0 model license.
  The same page also contains a line saying the model is "currently not supported on any All Models chipset". That wording is ambiguous and must be
  confirmed on the actual device before relying on it.
- **Whisper-Small** has Qualcomm-published assets for X Elite / X2 Elite (QNN / ONNX formats). Qualcomm publishes its own timing tables for it;
  those are Qualcomm's figures for Qualcomm's test setup and are **not** results of this project and are not reproduced here.
- **ONNX Runtime QNN execution provider** exists for Windows ARM64 (`onnxruntime-qnn`); the NPU backend needs quantized models with fixed shapes.
  This project does **not** use it.

## What this project implements
- `providers/qualcomm.py`: sends the same validated prompt used by the Transformers provider to the local GenieX server and validates the reply.
  Only loopback URLs are accepted, so content cannot leave the device through this provider.
- `providers/device.py`: reports OS, CPU string, ARM64 and whether the CPU string mentions Qualcomm / Snapdragon. It never infers an NPU.
- Technical panel (Settings page) shows each stage above with live values.

## What this project does NOT implement
- A Qualcomm Whisper / NPU speech-to-text path. Speech-to-text uses `faster-whisper` or Transformers Whisper on CPU/GPU if installed.
- Direct QNN / ONNX Runtime QNN inference, quantization, or model compilation.
- Any NPU utilization measurement.

## To make a claim like "runs on the Snapdragon NPU"
Complete `snapdragon-test-checklist.md` on the device and record evidence (Task Manager NPU graph screenshot, GenieX output, measured latency).
