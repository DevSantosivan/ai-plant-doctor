# 12 · Classroom experiment procedure

## Research question and science concept

**Gaano ka-consistent ang AI Plant Doctor sa visual identification ng healthy-looking, dry/wilted at non-leaf samples sa ating setup?** Water supports turgor and plant function; reduced turgor can lead to drooping. Heat, age, root damage, disease or overwatering can also change appearance. Leaf color, dryness or wilting alone cannot prove a need for water. If the activity also studies watering, use independent evidence such as soil moisture, watering history and whole-plant condition.

## Materials and sample preparation

- Computer/phone plus camera or image files and the initialized app.
- Clearly observed healthy-looking and dry or visibly wilted leaves; include a yellow example if available.
- Potted plant, paper or plastic controls, notebook, and consistent lighting/background.

Prepare test samples with IDs before scanning. Document condition independently using shape, flexibility, surface texture and other direct observations. If unsure, leave actual condition unverified and explain in notes. Avoid assigning a dry label by yellow color alone. Keep one item centered per test. If comparing conditions, keep distance, angle, background and lighting consistent, then deliberately change one variable in a second series.

## Run the trial

1. From project root, start npm start and open http://127.0.0.1:4200/ if using the local host. On a device already set up offline, confirm **Ready for offline use** when connected first. See [PWA instructions](10-OFFLINE-PWA.md).
2. Open **Live Scanner**. Start camera and allow access, or choose Upload image. Center one specimen in the corner guide and hold steady through the stabilization window.
3. Note the prediction, confidence, and whether a rescan was required. If comparing model reliability across attempts, decide beforehand whether to record the first attempt or allow a fixed number of rescans. Track rejected trials rather than quietly dropping hard cases.
4. Select **Record result**. For a chosen plastic/paper control, turn on **Allow non-leaf test records** first. If a face is used as a non-leaf demonstration, only use a consented or approved sample and avoid retaining identifiable images unnecessarily.
5. In **Results**, set the observed condition and add notes such as ID, angle, lighting, sample source and signs observed. A verified uncertain attempt counts as a miss for classroom accuracy.
6. Compare actual/prediction row by row. Use a tally of correct, incorrect, and pending. Export CSV or Print report. CSV includes the text measurements; print includes images.

## Analyze and conclude

Classroom accuracy = correct verified records ÷ all verified records × 100. Example only: 9 correct across 12 verified trials is 75%. Pending trials are excluded; log their count separately. Summarize dry/wilted misses, non-leaf false alarms, and rescans. Compare camera and uploaded images with the same framing, without treating repeated views of one leaf as independent specimens.

Suggested conclusion format: “Sa aming setup, correct ang AI sa ___ sa ___ verified trials. Nahihirapan ito sa ___. Posibleng nakaapekto ang ___. Para malaman kung kailangan ng tubig ang plant, hiwalay naming titingnan ang ___.” Report observations honestly even when the model disagrees.