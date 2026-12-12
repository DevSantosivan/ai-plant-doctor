# 13 · Teacher and client defense questions

1. **How did you develop it?** Angular and TypeScript for the browser, supervised training in Python, frozen export to TFJS, IndexedDB results and service worker cache. The exact stage order in chapter 02 is a reconstruction.
2. **What problem does it solve?** Gives students repeatable tools to compare visual AI predictions with observations.
3. **Is it machine learning or image processing?** Both. Crop/resize are explicit image processing; learned CNN scores come from supervised deep learning.
4. **Where did the dataset come from?** Mendeley, Zenodo soybean study and Wikimedia Commons, with file-level attribution and license sources in chapter 04.
5. **Did you collect every picture yourself?** The scripts use publisher archives, labeled CSVs and Commons files.
6. **How many images were used?** 1,242 train, 224 validation, 162 grouped test and 16 separate challenge photos.
7. **How were labels assigned?** Publisher class folders, expert soybean rating mapping, Commons category metadata or explicit named challenge types.
8. **How was healthy defined?** Healthy source labels, plus soybean rating 0 as least-wilted comparator, not an independent water measurement.
9. **How was dry or wilted defined?** Publisher dried/dry categories and soybean expert ratings 3–4; source definitions differ.
10. **What is a weak label?** A label inferred from metadata, such as a Commons category; incidental foliage may still be visible.
11. **How was leakage reduced?** Group IDs stay in one split and perceptual near-duplicates are screened. Specimen-level identity is incomplete.
12. **Why MobileNetV3-Small?** A compact pretrained image backbone is suitable for transferring visual features and shipping a roughly 4.1 MB graph and weights to a browser.
13. **Was a pretrained model used?** Yes, Keras ImageNet weights with the original head omitted.
14. **What is transfer learning?** Reuse feature weights and first train a new head on our three classes.
15. **What is fine-tuning?** Allow selected backbone layers to update at a smaller learning rate. The selected final checkpoint came from the transfer phase based on validation loss.
16. **How did you train the model?** TensorFlow/Keras on CPU in the recorded run, with augmentation, Adam, cross-entropy and validation checkpoints.
17. **What is image processing here?** Orientation correction, RGB conversion and square resizing for dataset images; square crop and resize for camera/uploads.
18. **Was OpenCV used?** No. Pillow/TensorFlow handle training images; Canvas/TFJS handle browser images.
19. **What are the inputs and outputs?** One browser batch [1,128,128,3] yields three softmax scores, using the training class order.
20. **Does the AI find exact leaf location?** The app center-crops using a visual guide. Model output is an image class and has no object box.
21. **How does AI distinguish healthy and dry leaves?** Learned features separate examples according to supervised labels. Shape, texture, color and background may contribute; individual decisions are not feature-attributed here.
22. **Why can a face become Not a Leaf?** Whole-image appearance can score highest for the broad non-leaf category. There is no face recognition stage and no verified face benchmark.
23. **What does a 99.3% prediction mean?** One input's winning softmax score is .993. The documented example at that score is brown paper.
24. **What is the actual overall accuracy?** 75.9% raw on 162 held-out images. Of the 77.8% accepted, accuracy was 80.2%.
25. **Can the model make mistakes?** Yes. 28 of 34 actual dry/wilted were raw classified as Healthy in the grouped test.
26. **How well did dry/wilted work?** 17.6% raw recall and zero correctly accepted among those 34 test examples.
27. **What is precision versus recall?** Precision asks how many predictions of a class were right; recall asks how many actual examples of that class were found.
28. **What does F1 do?** It is the harmonic mean of precision and recall, low if either input is low.
29. **How is uncertainty handled?** Each winning class has a threshold, and live classification also requires agreement across frames.
30. **Why is 99% the dry cutoff?** The validation sweep found no candidate that met the hard-coded minimum support and precision target for that class, so it used the fallback.
31. **How does the camera avoid flickering results?** Average the last five score vectors, require four agreeing thresholded labels and the newest agreeing.
32. **How does offline operation work?** The Angular service worker prefetches app and graph assets; TFJS runs locally. Records live in IndexedDB.
33. **Does it require a backend or Python at runtime?** Static hosting is used for the first load. There is no application/inference API and no Python runtime for scanning.
34. **Where are experiment images saved?** JPEG data URLs in IndexedDB after Record; they stay in that browser profile and origin.
35. **How is classroom accuracy calculated?** Exact correct matches over manually verified records. A verified Rescan is a missed classification.
36. **Can it determine whether a plant needs water?** A visual class cannot establish hydration. Check independent indicators such as soil moisture and whole-plant context.
37. **Which hardware tests were actually performed?** Chromium browser checks used a fixture. Physical camera switching and mobile hardware install were not established by those checks.
38. **Were synthetic images used?** No separate synthetic training dataset is shown. Online augmentation transforms real images; the test camera fixture replays a real held-out photo.
39. **What limitations should a client know?** Weak dry recall, small challenge sets, mixed backgrounds, selected species, local-only records, and unknown specimen identities for some data.
40. **Why does one green or yellow leaf not prove the classifier works?** One example tests an input; reliable conclusions need labeled, diverse held-out samples and explicit counting of rejects.

References: [datasets](04-DATASET-AND-IMAGE-PROCESSING.md), [training](05-AI-MODEL-TRAINING.md), [evaluation](06-MODEL-EVALUATION.md), [camera](08-LIVE-CAMERA-AND-INFERENCE.md), and [PWA](10-OFFLINE-PWA.md).