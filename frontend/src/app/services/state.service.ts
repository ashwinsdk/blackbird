// BlackBird UI. Personal, educational, and legitimate research use only.
import { Injectable, signal } from '@angular/core';

@Injectable({ providedIn: 'root' })
export class StateService {
  readonly latestJobId = signal<string | null>(null);
  readonly latestSchema = signal<string>('');

  setLatestJob(jobId: string): void {
    this.latestJobId.set(jobId);
  }

  setLatestSchema(schema: string): void {
    this.latestSchema.set(schema);
  }
}
