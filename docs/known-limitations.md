# Known limitations

1. **Heuristic, not a verdict.** Rules detect patterns, not truth. False positives and false negatives are expected. Weights are hand-set and not calibrated on data. No accuracy figure is claimed.
2. **English-first detection.** Hindi, Telugu and Urdu have only a few keywords. UI translations of explanations were written without native-speaker review.
3. **No threat intelligence.** Domains are never looked up, so nothing is labeled malicious or safe. The brand list is small and Indian/global-biased.
4. **Simplified domain parsing.** A short built-in list of two-level suffixes is used instead of the full public-suffix list.
5. **AI is optional and untested here.** Local LLM and speech models were not executed in the build environment (see `testing.md`).
6. **Qualcomm integration is unverified.** No NPU, runtime or benchmark claim is made. See `snapdragon.md`.
7. **No microphone capture, real-time call monitoring, voice-clone or speaker detection.** Voice analysis works on an uploaded recording's transcript only.
8. **OCR quality varies** with image quality; the text is editable before analysis. Non-English OCR needs extra language data.
9. **Single user, no authentication.** Intended to run on one personal machine bound to localhost.
10. **Redaction is pattern-based** and can miss unusual formats.
11. **Trend charts** use UTC days; time zones are not adjusted.
12. **Built and tested on Linux x86-64.** Windows and Windows-on-Snapdragon behaviour is untested.
13. **Bundle size:** the UI bundle is about 825 kB (about 240 kB gzipped); not optimized by code splitting.
14. Animation is limited to a short page fade (respects the OS reduced-motion setting) by design.
