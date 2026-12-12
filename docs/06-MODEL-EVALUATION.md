# 06 · How to read the actual model evaluation

**Artifact** 1.0-442e171aef. Evidence: [report.json](../public/model/report.json), [EVALUATION.md](../training/EVALUATION.md), [per-image predictions](../training/runs/predictions.json), [final training log](../training/final-training.log). Separate ang training/validation loss history, grouped held-out test statistics, challenge observations, at classroom results.

## Epoch measurements

Final run reached 8 transfer and 4 fine-tune epochs on CPU. By validation loss, epoch 5 of transfer was selected per source logic and log: train accuracy **91.63%**, validation accuracy **66.07%**, val_loss **0.8305**. Highest transfer validation accuracy was **69.20%** (epoch 2, different checkpoint). Fine-tune epoch 4 reported **94.93%** train and **64.29%** validation. Those last-epoch values are not the test accuracy of the exported graph.

## Grouped test metrics

- **123 / 162 = 75.9%** raw top-1. Argmax lang, no rejection.
- **126 / 162 = 77.8%** coverage. Number of images passing their winning class threshold.
- **101 / 126 = 80.2%** accuracy among accepted. Rejected samples are excluded from this denominator. Correct-and-accepted across all test samples is **101 / 162 ≈ 62.3%** (derived).
- **46.9%** raw accuracy for grayscale-converted copies of the same test set. This is a diagnostic under color removal, separate from a new independent grayscale dataset.

| Actual ↓ / raw predicted → | Healthy | Dry/Wilted | Not a Leaf | Total |
| --- | ---: | ---: | ---: | ---: |
| Healthy | 80 | 1 | 1 | 82 |
| Dry/Wilted | 28 | 6 | 0 | 34 |
| Not a Leaf | 1 | 8 | 37 | 46 |

| Class | Precision | Recall | F1 | Cutoff |
| --- | ---: | ---: | ---: | ---: |
| Healthy | 73.4% | 97.6% | 83.8% | 50% |
| Dry/Wilted | 40.0% | 17.6% | 24.5% | 99% |
| Not a Leaf | 97.4% | 80.4% | 88.1% | 90% |

Precision = TP/(TP+FP): of those predicted healthy, 80 / 109. Recall = TP/(TP+FN): of actual healthy, 80 / 82. F1 = harmonic mean, 2 × precision × recall / (precision + recall). Support is the actual class count, row total. Diagonal is correct, off-diagonal reveals confusion. Twenty-eight of 34 actual dry/wilted were raw classified healthy; 24 of those 28 passed the Healthy cutoff. None of the 34 was correctly accepted as Dry/Wilted.

Actual calibration from [train.py:87](../training/train.py#L87):

```python
def thresholds(truth, scores):
    predicted = scores.argmax(axis=1)
    confidence = scores.max(axis=1)
    output = []
    for label in range(3):
        candidates = []
        for threshold in np.arange(.50, 1.0, .025):
            accepted = (predicted == label) & (confidence >= threshold)
            if accepted.sum() >= 5 and (truth[accepted] == label).mean() >= .80:
                candidates.append(float(round(threshold, 3)))
        output.append(candidates[0] if candidates else .99)
    return output
```

argmax chooses index for each validation image; max supplies confidence. For each label, candidate scores from .50 in .025 increments through .975 are checked. The boolean mask selects predicted-label matches at each cutoff. The first candidate with at least five accepted rows and ≥80% precision is selected. If none qualifies, .99 is fallback. The Dry/Wilted cutoff reflects this fallback. In application inference, the cutoff is used for the winning label. Actual live acceptance is further gated by five-frame agreement. These statistics come from individual photos, not five-frame sequences.

## Challenge and confidence

All 3 dry brown challenge photos returned Rescan even though 2 raw winners were Dry/Wilted. Two yellow leaves lacked ground truth; one returned Healthy at 77.5%, one Rescan (raw Not a Leaf at 87.9%). Green plastic and paper had both accepted Not a Leaf examples and rescans. Both hands and both empty wall backgrounds produced raw Not a Leaf and were rejected. Both selected artificial foliage samples and the rock were accepted non-leaf. These groups are small, domain-specific checks.

**A reported 99.3% face prediction** would mean that the highest softmax score for that input was 0.993 for Not a Leaf. In webcam mode it can be a max on averaged scores. The model is assigning an image class; it has no separate face/person recognizer. The available challenge report's verified 99.3% example is **brown paper**, not a face benchmark. No controlled face test or face-score evidence was found. Confidence describes relative scores for one input and isn't established as calibrated probability of correctness. Accuracy measures correct answers across a labeled population, with a stated denominator. Classroom accuracy is yet another measure using only manually verified local records.

Sample size, source/lighting biases, uncertain labels outside the controlled sets, weak dry recall, and failure on some mixed scenes limit generalization. Use as an experiment on visual classification, with hydration checked separately.

## Export verification versus model quality

For this documentation pass, I reran the read-only [TFJS parity check](../scripts/verify-model.mjs), which passed on 17 held-out images. It reconstructs the graph from local JSON/binary, reshapes stored 384×384 RGB bytes, resizes with the browser's TFJS settings and requires the biggest absolute output difference per photo versus Python TensorFlow to be below 0.002. Parity validates implementation consistency for those inputs; it does not improve recall or verify a physical camera.
