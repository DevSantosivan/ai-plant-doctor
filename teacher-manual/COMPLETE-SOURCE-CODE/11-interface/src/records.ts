import { LeafClass, Prediction } from './model';

export interface RecordEntry extends Prediction {
  id: number; image: string; actual: LeafClass | ''; notes: string; date: string;
}

// Lesson 11 uses memory while you learn the interface. Lesson 12 replaces this file.
export class Records {
  private rows: RecordEntry[] = [];
  private nextId = 1;
  async list() { return this.rows.slice(); }
  async add(record: Omit<RecordEntry, 'id'>) {
    const id = this.nextId++;
    this.rows.push({ ...record, id });
    return id;
  }
  async edit(id: number, patch: Partial<Pick<RecordEntry, 'actual' | 'notes'>>) {
    this.rows = this.rows.map(row => row.id === id ? { ...row, ...patch } : row);
  }
  async remove(id: number) { this.rows = this.rows.filter(row => row.id !== id); }
  async clear() { this.rows = []; }
}
