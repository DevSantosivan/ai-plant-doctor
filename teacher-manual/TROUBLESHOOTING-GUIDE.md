# Troubleshooting guide

1. **Node or Python is missing.** Open a new PowerShell. Run node --version and py -3.12 --version. Use the official installers in Lesson 1. Use npm.cmd when PowerShell blocks npm.ps1.
2. **npm cannot read package.json.** Run Get-Location. You should be in the empty project you created, with package.json and package-lock.json at its root. Correct any double extension such as package.json.txt. Run npm ci again after restoring the exact lockfile.
3. **The server says the address is in use.** Stop your earlier process with Ctrl+C or set $env:PLANT_PORT='4235' before npm start. Open the port printed in that terminal. A different origin means different records and cache.
4. **Python imports fail.** Use .venv/Scripts/python.exe so the correct environment runs. Reinstall from training/requirements.txt in that environment.
5. **Dataset minimum fails.** Each split needs at least five usable photos per class after near-duplicate removal. Add distinct real photos. Keep the same specimen in one split. Fix corrupted or hidden-extension files.
6. **A publisher download fails.** A source can be offline, rate-limited or reject ZIP range requests. Retry later, use the classroom path or consult the publisher notes. Do not replace real labels with invented labels to force a build.
7. **Training fails while loading pretrained weights.** Confirm internet access during the first run. The export only works after the Keras checkpoint exists. Keep the CPU-friendly short epoch settings for the first practice.
8. **Dry/wilted detection performs poorly.** Preserve the failure in Results. Review lighting, background and source labels, add diversity in future training data, and report coverage and recall. Do not relax a threshold solely to improve a result on its held-out test.
9. **Model unavailable.** Check public/model for exactly named model.json, weights.bin and report.json from the same export. Run parity, rebuild and check the model requests in DevTools.
10. **Camera blocked.** Use loopback or trusted HTTPS. Open browser site permissions, allow camera, close competing camera programs or use upload. Physical switching is device-dependent.
11. **Results disappear after reload.** Lesson 11 deliberately uses temporary memory. Apply Lesson 12. Keep the same profile and URL origin. Site data deletion removes local records.
12. **Offline refresh fails.** Go online and load the production build until Ready for offline use. Use DevTools Network > Offline, reload the same origin, and retry one previously available photo. First-time use from a new offline profile cannot prefetch assets.
13. **Make a reproducible bug report.** Note lesson number, versions, command, first error line, and what you expected. Exclude student names, private images and sensitive paths before sharing.
