// BlackBird UI. Personal, educational, and legitimate research use only.
import { CommonModule } from '@angular/common';
import { Component, OnDestroy, OnInit } from '@angular/core';
import { ActivatedRoute, Router, RouterLink } from '@angular/router';
import { Subject, interval, switchMap, takeUntil } from 'rxjs';

import { ApiService } from '../../services/api.service';
import { JobProgress } from '../../models';

@Component({
  selector: 'app-progress',
  standalone: true,
  imports: [CommonModule, RouterLink],
  templateUrl: './progress.component.html',
  styleUrl: './progress.component.css'
})
export class ProgressComponent implements OnInit, OnDestroy {
  private readonly destroy$ = new Subject<void>();
  jobId = '';
  progress: JobProgress = {
    pages_crawled: 0,
    queue_size: 0,
    visited: 0,
    memory_used_gb: 0,
    status: 'queued'
  };

  constructor(
    private readonly route: ActivatedRoute,
    private readonly api: ApiService,
    private readonly router: Router
  ) { }

  ngOnInit(): void {
    this.jobId = this.route.snapshot.paramMap.get('id') ?? '';

    interval(1800)
      .pipe(
        takeUntil(this.destroy$),
        switchMap(() => this.api.getProgress(this.jobId))
      )
      .subscribe({
        next: (progress) => {
          this.progress = progress;
          if (progress.status === 'completed') {
            this.router.navigate(['/results', this.jobId]);
          }
        },
        error: () => {
          this.progress.status = 'failed';
          this.progress.error = 'Unable to fetch progress updates.';
        }
      });
  }

  ngOnDestroy(): void {
    this.destroy$.next();
    this.destroy$.complete();
  }

  get crawlRatio(): number {
    const denominator = this.progress.queue_size + this.progress.pages_crawled;
    if (denominator <= 0) {
      return 5;
    }
    return Math.min(100, Math.round((this.progress.pages_crawled / denominator) * 100));
  }
}
