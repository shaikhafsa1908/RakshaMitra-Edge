# 90-second competition demo

Presenter / project owner: **HAFSA SHAIK** · Product: **RakshaMitra Edge** · Tagline: *Your Digital Safety. Powered by Private AI.*

All examples are fictional (use the built-in sample buttons). Do not paste real messages, numbers or accounts.

## Before you start (2 minutes)
1. Start the app (`deployment.md`), open `http://127.0.0.1:8000`.
2. Settings > pick the language and theme. Privacy Center > **Clear all history** so the dashboard starts empty.
3. Decide honestly which provider you are demonstrating (`mock` unless the checklist in `snapdragon-test-checklist.md` has passed on the device).

## Script (about 90 seconds)
| Time | Screen | Say | Do |
|---|---|---|---|
| 0:00-0:10 | Overview | "Scam messages, links and calls are everywhere. RakshaMitra Edge checks them privately, on your own PC, and shows *why* it is suspicious." | Point at the three chips: provider, on this device, cloud: no |
| 0:10-0:30 | Message Guardian | "A rules engine, not a black box, decides the score." | Click **Fake KYC + OTP**, Analyze. Show score, evidence with matched text, recommended actions, limitations |
| 0:30-0:45 | Link Scanner | "It never opens the link. It reads the address itself." | Click **Look-alike domain**, Scan. Show `paypa1` evidence and the "never opened" banner |
| 0:45-0:55 | Message Guardian | "It avoids false alarms too." | Click **Legitimate OTP notice**. Low risk; mention a low score is not a guarantee |
| 0:55-1:10 | Screenshot or Voice | "Screenshots go through local OCR; voice recordings through local speech-to-text, and you can correct the text before analysis." | Upload a prepared fictional screenshot, Extract text, Analyze. (If speech-to-text is not installed, show the transcript-entry fallback and say so) |
| 1:10-1:20 | Privacy Center | "Sensitive values are masked before storage. You can delete one record or everything." | Show stored vs not stored; click nothing destructive on stage |
| 1:20-1:30 | Settings (technical panel) | "Here is the real status. The Qualcomm stages are shown honestly: the integration is implemented, NPU execution is pending verification on Snapdragon hardware." | Scroll to the Qualcomm stages. If you completed the checklist, state only what you recorded |

## Say / do not say
- Say: "heuristic", "explains its evidence", "runs on this device", "pending Snapdragon verification" (unless verified).
- Do not say: "100% accurate", "detects all scams", "fully offline" (unless you verified it), "runs on the NPU" (unless C7 in the checklist has evidence), any benchmark number you did not measure.

## What is actually working vs not
| Working (tested) | Fallback / limited | Not implemented or not verified |
|---|---|---|
| Message and link rules, scoring, masking, history, reports, dashboards, privacy controls, quiz, multilingual knowledge-base assistant, OCR (if Tesseract installed) | Template explanations when no AI model runs; manual transcript when speech-to-text is missing | Local LLM and Whisper inference (untested here), GenieX client against real server, NPU execution, benchmarks, microphone / live call monitoring |

## Likely judge questions
- *How do you know the AI did not invent the score?* The score is computed before the AI runs and the AI's output is rejected if it adds fields, cites unknown evidence or states another score (tests in `test_providers.py`).
- *Is it really private?* By design nothing is sent off-device and the Qualcomm provider only accepts loopback addresses; this is not an independent network audit.
- *Accuracy?* We make no accuracy claim; rules are hand-set and untested on real-world data.
- *Why Snapdragon?* On-device inference keeps private content local; the integration is built for it and awaits on-device verification.
