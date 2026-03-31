// BlackBird UI. Personal, educational, and legitimate research use only.
import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

import { JobDetail, JobListItem, JobProgress, ScrapeRequest } from '../models';

@Injectable({ providedIn: 'root' })
export class ApiService {
  private readonly baseUrl = 'http://127.0.0.1:8000/api';

  constructor(private readonly http: HttpClient) { }

  health(): Observable<{ status: string }> {
    return this.http.get<{ status: string }>(`${this.baseUrl}/health`);
  }

  startScrape(payload: ScrapeRequest): Observable<{ job_id: string; status: string }> {
    return this.http.post<{ job_id: string; status: string }>(`${this.baseUrl}/scrape`, payload);
  }

  getProgress(jobId: string): Observable<JobProgress> {
    return this.http.get<JobProgress>(`${this.baseUrl}/progress/${jobId}`);
  }

  getJob(jobId: string): Observable<JobDetail> {
    return this.http.get<JobDetail>(`${this.baseUrl}/scrape/${jobId}`);
  }

  history(limit = 40): Observable<JobListItem[]> {
    return this.http.get<JobListItem[]>(`${this.baseUrl}/history?limit=${limit}`);
  }

  searchHistory(query: string): Observable<JobListItem[]> {
    return this.http.get<JobListItem[]>(`${this.baseUrl}/history/search?q=${encodeURIComponent(query)}`);
  }

  exportUrl(jobId: string, format: 'json' | 'csv' | 'md'): string {
    return `${this.baseUrl}/export/${jobId}.${format}`;
  }
}
