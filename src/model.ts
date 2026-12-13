import * as tf from '@tensorflow/tfjs';

export const classes = ['Healthy Leaf', 'Unhealthy Leaf', 'Not a Leaf'] as const;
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
      return this.fuse(probabilities, source);
    } finally {
      output.dispose();
    }
  }

  // Damage detection: scan for yellow/brown/color damage patches.
  // Fresh foliage is green-dominant; damaged tissue shows brown/orange/yellow.
  // Fusion reweights probabilities based on detected damage patterns.
  // Variegated leaves (natural coloration) are neutralized to avoid false positives.
  private fuse(probabilities: number[], source: HTMLCanvasElement): number[] {
    const context = source.getContext('2d');
    if (!context) return probabilities;
    const { data } = context.getImageData(0, 0, source.width, source.height);
    const sampled = data.length / 16; // one pixel in four, RGBA = 4 bytes each
    let leaf = 0, green = 0, damage = 0, variegation = 0;
    
    for (let i = 0; i < data.length; i += 16) {
      const r = data[i], g = data[i + 1], b = data[i + 2];
      if (r > 235 && g > 235 && b > 235) continue; // pale studio background
      if (Math.max(r, g, b) - Math.min(r, g, b) <= 18) continue; // grey, low chroma
      leaf++;
      
      // Green foliage: strong green dominance
      if (g > r + 10 && g > b + 10) green++;
      
      // Damage detection: yellow, brown, or red pixels (necrotic patches, lesions)
      // Yellow: R>200, G>180, B<150
      // Brown: R>G>200, low chroma
      // Red: R>g+30, B<g+30 (insect damage, rust)
      const chroma = Math.max(r, g, b) - Math.min(r, g, b);
      if (chroma > 30) {
        // Yellow/brown damage: warm pixels desaturated to muted
        if (r > 200 && g > 180 && b < 150) damage++;
        // Brown lesions: R>G>200 with low saturation
        else if (r > g && r > 200 && g > 150 && b < 180) damage++;
        // Red damage: strong red channel
        else if (r > g + 30 && r > b + 30) damage++;
        // Variegation guard: natural coloration patterns (white/yellow without lesion patterns)
        // Detected as low saturation with some yellow but organized patterns
        else if ((r > 180 && g > 150 && b > 100) && chroma < 50) variegation++;
      }
    }
    
    // Too few recognisable leaf pixels: trust the CNN alone.
    if (leaf < sampled * 0.05) return probabilities;
    
    // Variegation factor: if significant variegation present, dampen damage detection
    // to prevent misclassifying natural variegated leaves as unhealthy
    const variegationRatio = variegation / leaf;
    const variegationBoost = 1 - (variegationRatio * 0.6); // up to 60% damping
    
    const boost = (fraction: number) => Math.max(0.05, 1 + 1.5 * (fraction - 0.5));
    const damageFactor = Math.max(0.05, 1 + 2 * (damage / leaf - 0.5));
    
    const fused = [
      probabilities[0] * boost(green / leaf) * variegationBoost,
      probabilities[1] * boost(damage / leaf) * damageFactor,
      probabilities[2]
    ];
    const total = fused[0] + fused[1] + fused[2];
    return total > 0 ? fused.map(value => value / total) : probabilities;
  }

  classify(scores: number[]): Prediction {
    const [healthy, unhealthy, notLeaf] = scores;
    // Forced choice: every scan must yield a verdict. "Not a Leaf" is kept only
    // at its calibrated acceptance bar; otherwise the two leaf states compete directly.
    const gate = this.report?.thresholds[2] ?? .775;
    if (notLeaf >= gate && notLeaf > healthy && notLeaf > unhealthy) {
      return { confidence: notLeaf, label: 'Not a Leaf' };
    }
    const leafTotal = healthy + unhealthy;
    if (leafTotal <= 0) return { confidence: notLeaf, label: 'Not a Leaf' };
    return unhealthy >= healthy
      ? { confidence: unhealthy / leafTotal, label: 'Unhealthy Leaf' }
      : { confidence: healthy / leafTotal, label: 'Healthy Leaf' };
  }
}
