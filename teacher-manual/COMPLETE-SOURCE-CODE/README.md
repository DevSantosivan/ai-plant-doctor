# Complete source sheets

Use a new folder for your project and follow the teacher manual in order. The numbered folders are complete file contents for that lesson, shown under their intended paths. Create each file in VS Code and paste the corresponding source sheet. Install-Lesson.ps1 is an optional file-by-file installer for the same exercises. It starts with an empty destination in Lesson 2 and replaces only the files named in later stages.

- 02-setup bootstraps the Angular build configuration and Node static server.
- training contains classroom acquisition, the publisher pipeline, separate fit/score/export commands, the report generator and fixture utility.
- 08-first-page, 09-camera and 10-inference are distinct compilable learning stages.
- 11-interface introduces the complete interface and a temporary in-memory records service.
- 12-records changes that service to IndexedDB.
- 13-offline adds the manifest, installation icons and production service-worker configuration.
- SAMPLE-DATA contains a small, attributed set of real photos for practicing the pipeline. Its scores are not a benchmark.
- REFERENCE-MODEL is optional. It preserves the original reference GraphModel for comparison and classroom fallback. Train and export your own model before substituting it.
- QA contains browser and model verification files. The browser reference sweep uses identified photos and a simulated camera.

No source sheet requires files from the original workspace. The bundled package lock and optional reference weights are files to transfer byte-for-byte. You generate your own model artifacts by running the training lessons.
