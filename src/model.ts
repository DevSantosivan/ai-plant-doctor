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

  // Damage detection: scan for brown/red necrotic patches and chlorotic yellow.
  // Fresh foliage is green-dominant; damaged tissue shows brown/orange/red tones.
  // Fusion blends pixel-ratio evidence with the CNN output — damage outweighs green
  // because lesions on a green blade = Unhealthy even when covering a minority area.
  // Variegated / natural yellow leaves (no green tissue underneath) stay Healthy.
  private fuse(probabilities: number[], source: HTMLCanvasElement): number[] {
    const context = source.getContext('2d');
    if (!context) return probabilities;
    const { data } = context.getImageData(0, 0, source.width, source.height);
    const sampled = data.length / 16; // one pixel in four, RGBA = 4 bytes each
    let leaf = 0, green = 0, brownDamage = 0, yellowDamage = 0, variegation = 0;
    
    for (let i = 0; i < data.length; i += 16) {
      const r = data[i], g = data[i + 1], b = data[i + 2];
      if (r > 235 && g > 235 && b > 235) continue; // pale studio background
      if (Math.max(r, g, b) - Math.min(r, g, b) <= 18) continue; // grey, low chroma
      leaf++;
      
      // Green foliage: strong green dominance
      if (g > r + 8 && g > b + 8) { green++; continue; }
      
      const warmDominant = r > 90 && r >= g && r >= b && r - g > 12 && r - b > 12;
      if (warmDominant) {
        // Saturated yellow chlorosis: yellow turning into necrosis on a blade.
        if (r > 180 && g > 150 && b < 125) { yellowDamage++; continue; }
        // Pale cream / natural variegation: bright, colours close together.
        if (r > 200 && g > 170 && b > 130 && Math.max(r, g, b) - Math.min(r, g, b) < 45) {
          variegation++; continue;
        }
        // Brown / red necrotic lesion.
        brownDamage++; continue;
      }
      // Pale yellow / cream natural colouring (not on green-dominant path above).
      if (r > 170 && g > 150 && b >= 125 && Math.max(r, g, b) - Math.min(r, g, b) < 50) {
        variegation++;
      }
    }
    
    // Too few recognisable leaf pixels: trust the CNN alone.
    if (leaf < sampled * 0.05) return probabilities;
    
    const greenRatio = green / leaf;
    const variegationRatio = variegation / leaf;
    // Uniform yellow leaves have no green tissue: their yellow is natural colour,
    // not chlorotic damage on a green blade.
    const damageRatio = (brownDamage + (greenRatio > 0.15 ? yellowDamage : 0)) / leaf;
    
    const leafProb = probabilities[0] + probabilities[1];
    if (leafProb <= 0) return probabilities;
    
    const evidence = greenRatio + damageRatio;
    if (evidence < 0.05) return probabilities;
    
    // Damage on a green leaf is decisive even when lesions cover a minority of
    // the blade, so damage evidence outweighs green evidence 3:1.
    const colorUnhealthy = (damageRatio * 3) / (damageRatio * 3 + Math.max(greenRatio, 0.02));
    let weight = Math.min(0.88, evidence * 1.1 + damageRatio * 1.6);
    weight *= 1 - variegationRatio * 0.6; // variegation guard
    weight = Math.max(0, Math.min(0.88, weight));
    
    const cnnUnhealthyShare = probabilities[1] / leafProb;
    const blendedShare = cnnUnhealthyShare * (1 - weight) + colorUnhealthy * weight;
    
    return [
      leafProb * (1 - blendedShare),
      leafProb * blendedShare,
      probabilities[2],
    ];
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
