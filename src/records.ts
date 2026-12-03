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

