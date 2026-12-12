import * as tf from '@tensorflow/tfjs';

export const classes = ['Healthy Leaf', 'Dry/Wilted Leaf', 'Not a Leaf'] as const;
export type LeafClass = typeof classes[number];
export const uncertain = 'Uncertain / Rescan';
export interface Prediction { label: LeafClass | typeof uncertain; confidence: number }
export interface Report {
  version: string; architecture: string; size: number; input: number; thresholds: number[];
  accuracy: number; coverage: number; acceptedAccuracy: number | null; confusion: number[][];
  classes: { label: string; precision: number; recall: number; f1: number; support: number }[];
  counts: Record<string, number[]>; sources: string[];
}

export class LeafModel {
  report?: Report;
  private graph?: tf.GraphModel;

  async load() {
    // cache:'reload' bypasses the HTTP cache so a fresh build is never shadowed
    // by an old model bundle on locally served dist folders.
    const response = await fetch('model/report.json', { cache: 'reload' });
    if (!response.ok) throw new Error('The local model report is missing.');
    const report: Report = await response.json();
    if (report.thresholds.length !== classes.length) throw new Error('Invalid model metadata.');
    await tf.ready();
    const graph = await tf.loadGraphModel('model/model.json', { requestInit: { cache: 'reload' } });
    this.graph = graph;
    this.report = report;
  }

  async predict(source: HTMLCanvasElement): Promise<number[]> {
    if (!this.graph || !this.report) throw new Error('The local model is unavailable.');
    const graph = this.graph;
    const input = this.report.input;
    const output = tf.tidy(() => {
      const pixels = tf.browser.fromPixels(source);
      const resized = tf.image.resizeBilinear(pixels, [input, input], false, true);
      const result = graph.predict(resized.toFloat().expandDims(0));
      if (!(result instanceof tf.Tensor)) {
        throw new Error('The local model returned an unsupported output.');
      }
      return result;
    });
    try {
      const probabilities = Array.from(await output.data());
      if (probabilities.length !== classes.length || probabilities.some(value => !Number.isFinite(value))) {
        throw new Error('The local model returned an invalid prediction.');
      }
      return probabilities;
    } finally {
      output.dispose();
    }
  }

  classify(scores: number[]): Prediction {
    const [healthy, dry, notLeaf] = scores;
    // Forced choice: every scan must yield a verdict. "Not a Leaf" is kept only
    // at its calibrated acceptance bar; otherwise the two leaf states compete directly.
    const gate = this.report?.thresholds[2] ?? .775;
    if (notLeaf >= gate && notLeaf > healthy && notLeaf > dry) {
      return { confidence: notLeaf, label: 'Not a Leaf' };
    }
    const leafTotal = healthy + dry;
    if (leafTotal <= 0) return { confidence: notLeaf, label: 'Not a Leaf' };
    return dry >= healthy
      ? { confidence: dry / leafTotal, label: 'Dry/Wilted Leaf' }
      : { confidence: healthy / leafTotal, label: 'Healthy Leaf' };
  }
}
