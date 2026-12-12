# Presentation outline (owner: HAFSA SHAIK)

Content for a slide deck. Fill the "Test results" slide only with numbers from the latest `testing.md` run, and the Snapdragon slide only with checklist evidence.

1. **Title** - RakshaMitra Edge: Your Digital Safety. Powered by Private AI. HAFSA SHAIK.
2. **Problem** - People receive OTP, UPI, KYC, job, delivery and remote-access scams by SMS, chat, link and call. Cite a source and year for any statistic you add; none is included here.
3. **Existing challenges** - Opaque verdicts, cloud upload of private content, English-only tools, no guidance on next steps.
4. **Solution** - Private, explainable screening of messages, links, screenshots and voice recordings with clear next steps.
5. **Multimodal analysis** - Message / link / screenshot (OCR) / voice (speech-to-text) all converge on one rules engine.
6. **Explainable detection** - Score from rules, evidence with matched text, recommended actions, limitations. Screenshot of a result.
7. **Privacy-first architecture** - Masking, local processing, no link opening, deletion controls, honest provider labeling.
8. **Snapdragon deployment** - Provider interface + GenieX client implemented; verification checklist; status table from `snapdragon.md`. State "pending verification" unless done.
9. **Technical implementation** - FastAPI, SQLite, React/TypeScript, provider abstraction with validated AI output and fallback.
10. **Actual test results** - Latest numbers from `testing.md` (backend 126 passed, frontend 32 passed at time of writing) and what is untested.
11. **Future work** - Qualcomm speech path, calibrated rules on labeled data, native-speaker review of translations, threat-intelligence lookups (opt-in), mobile companion.
12. **Thank you / demo** - HAFSA SHAIK, github.com/shaikhafsa1908/rakshamitra-edge (only after you decide to publish).
