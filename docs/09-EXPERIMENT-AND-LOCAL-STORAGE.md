# 09 · Experiment recording and browser storage

## Schema and service

Exact [src/records.ts](../src/records.ts#L1):

```typescript
import { LeafClass, Prediction } from './model';

export interface RecordEntry extends Prediction {
  id: number; image: string; actual: LeafClass | ''; notes: string; date: string;
}
export class Records {
  private db = new Promise<IDBDatabase>((resolve, reject) => {
    const request = indexedDB.open('ai-plant-doctor', 1);
    request.onupgradeneeded = () => request.result.createObjectStore('tests', { keyPath: 'id', autoIncrement: true });
    request.onsuccess = () => resolve(request.result);
    request.onerror = () => reject(request.error);
  });

  private async run<T>(mode: IDBTransactionMode, action: (store: IDBObjectStore) => IDBRequest<T>) {
    const db = await this.db;
    return new Promise<T>((resolve, reject) => {
      const transaction = db.transaction('tests', mode);
      const request = action(transaction.objectStore('tests'));
      transaction.oncomplete = () => resolve(request.result);
      transaction.onabort = () => reject(transaction.error);
    });
  }

  list() { return this.run('readonly', store => store.getAll()); }
  add(record: Omit<RecordEntry, 'id'>) { return this.run('readwrite', store => store.add(record)); }
  async edit(id: number, patch: Partial<Pick<RecordEntry, 'actual' | 'notes'>>) {
    const db = await this.db;
    return new Promise<void>((resolve, reject) => {
      const transaction = db.transaction('tests', 'readwrite');
      const store = transaction.objectStore('tests');
      const lookup = store.get(id);
      lookup.onsuccess = () => {
        if (lookup.result) store.put({ ...lookup.result, ...patch });
      };
      transaction.oncomplete = () => resolve();
      transaction.onabort = () => reject(transaction.error);
    });
  }
  remove(id: number) { return this.run('readwrite', store => store.delete(id)); }
  clear() { return this.run('readwrite', store => store.clear()); }
}
```

- Lines 1–5 extend Prediction (label and confidence) with generated numeric id, JPEG data URL image, actual dropdown label or empty sentinel, notes, and ISO timestamp.
- Lines 6–12 open **ai-plant-doctor**, version **1**. First upgrade creates **tests** keyed by id with autoIncrement. The Promise resolves database connection or rejects on error.
- Lines 14–22 wait for the database, start a read-only or read-write transaction, invoke the passed request on the store, and resolve at transaction completion. Abort means failure; a request result alone is not the commit.
- Lines 24–25 read all and add a row whose id the store supplies.
- Lines 26–37 read-modify-write in one read-write transaction. Partial/Pick limits edits to actual and notes; missing record results in no update. The preserved prediction provides a stable comparison.
- Lines 39–40 delete one ID or clear records. Clear does not rebuild the store or promise a reset of its ID counter.

## Scanner → result row → export

Exact [src/main.ts:272](../src/main.ts#L272):

```typescript
  async record() {
    const prediction = this.prediction();
    if (!prediction || !this.canRecord() || !this.lastFrame || this.saving()) return;
    this.saving.set(true);
    try {
      const id = await this.records.add({ ...prediction, image: this.lastFrame.toDataURL('image/jpeg', .88), actual: '', notes: '', date: new Date().toISOString() });
      await this.refresh();
      this.message.set('Test ' + id + ' recorded. Verify the observation in Experiment Results.');
    } catch {
      this.message.set('This test could not be stored on this device.');
    } finally {
      this.saving.set(false);
    }
  }

  async edit(row: RecordEntry, patch: Partial<Pick<RecordEntry, 'actual' | 'notes'>>) {
    try {
      await this.records.edit(row.id, patch);
      await this.refresh();
    } catch {
      this.message.set('The observation could not be saved.');
    }
  }

  async remove() {
    const selection = this.confirmation();
    this.confirmation.set(null);
    try {
      if (selection === 'clear') await this.records.clear();
      else if (selection !== null) await this.records.remove(selection);
      await this.refresh();
    } catch {
      this.message.set('The local records could not be deleted.');
    }
  }

  confirm(dialog: HTMLDialogElement, selection: number | 'clear') {
    this.confirmation.set(selection);
    dialog.showModal();
  }

  value(target: EventTarget | null) { return (target as HTMLInputElement).value; }
  actual(target: EventTarget | null): LeafClass | '' {
    return classes.find(label => label === this.value(target)) ?? '';
  }
  correct(row: RecordEntry) { return !row.actual ? 'Pending' : row.actual === row.label ? 'Correct' : 'Incorrect'; }

  exportCsv() {
    const escape = (value: unknown) => {
      const string = String(value);
      const protectedValue = /^\s*[=+@-]|^[\t\r\n]/.test(string) ? "'" + string : string;
      return '"' + protectedValue.replaceAll('"', '""') + '"';
    };
    const rows = this.entries().map(row => [row.id, row.actual, row.label, (row.confidence * 100).toFixed(1) + '%', this.correct(row), row.notes, row.date]);
    const csv = [['Test number', 'Actual condition', 'AI prediction', 'Confidence', 'Outcome', 'Notes', 'Date and time (UTC)'], ...rows]
      .map(row => row.map(escape).join(',')).join('\r\n');
    const url = URL.createObjectURL(new Blob(['\ufeff', csv], { type: 'text/csv;charset=utf-8' }));
    const link = document.createElement('a');
    link.href = url;
    link.download = 'plant-doctor-experiment.csv';
    link.click();
    window.setTimeout(() => URL.revokeObjectURL(url), 1000);
  }

  print() { window.print(); }
```

record() blocks missing prediction/lastFrame, repeated clicks during save, and non-leaf cases without explicit opt-in. The current frame serializes to JPEG at .88. Prediction is spread into the row with empty actual/notes and a new UTC ISO timestamp. refresh sorts by descending id and corrects out-of-range pagination; the template re-renders on signal update. Success/failure feedback is shown. The capture is the last analyzed square, while the live score can summarize five frames.

edit() uses the actual/notes patch and refreshes. remove() checks selected ID versus 'clear' and uses the appropriate IndexedDB method, then refreshes. confirm() presents a modal, with commit only after confirming. actual() validates dropdown input against the three real labels. correct() returns Pending for empty actual, else exact equality. A verified Uncertain / Rescan normally counts as Incorrect because it cannot equal the actual dropdown class.

csv escape() converts to string, prefixes a single quote for formula-like leading text, doubles embedded quotes and wraps fields in quotes. The exported snapshot includes **all records**, metadata and UTC date; no JPEG bytes in CSV. Join columns with commas and CRLF rows, add UTF-8 BOM, create Blob URL, click download, then revoke URL. print() invokes native window.print(); [app.html:102](../src/app.html#L102) renders a separate print-only full table including images and notes, with [SCSS print rules](../src/styles.scss#L150).

## Reading historical results and calculating accuracy

[Signals in main.ts:26](../src/main.ts#L26) compute verified and exact matches / verified count. No verified results means null and an empty display value. Example: 8 correct, 2 incorrect, 3 pending means **80%**, denominator 10. Results UI filters by query matching id/label/actual/notes/date and filter matching all, unverified or prediction label. Visible page uses 8 rows. Search/pagination affect the screen view; published CSV and printed report read entries() in full.

IndexedDB is scoped by scheme/host/port and browser profile. Offline and online on the same origin use the same records. Changing port, switching between localhost and 127.0.0.1, changing profile, or clearing site data can hide/remove them. The app has no external synchronization. Store transaction errors and browser quota can limit persistence. Camera processing stays local, but intentionally recorded photos remain in the store until deleted.