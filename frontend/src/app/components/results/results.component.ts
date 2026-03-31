// BlackBird UI. Personal, educational, and legitimate research use only.
import { CommonModule } from '@angular/common';
import { Component, OnInit } from '@angular/core';
import { ActivatedRoute } from '@angular/router';

import { ApiService } from '../../services/api.service';
import { JobDetail, JobPayloadPage } from '../../models';

@Component({
  selector: 'app-results',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './results.component.html',
  styleUrl: './results.component.css'
})
export class ResultsComponent implements OnInit {
  jobId = '';
  loading = true;
  error = '';
  job: JobDetail | null = null;
  selectedPageUrl = '';
  showSystemPages = false;

  constructor(
    private readonly route: ActivatedRoute,
    private readonly api: ApiService
  ) { }

  ngOnInit(): void {
    this.jobId = this.route.snapshot.paramMap.get('id') ?? '';
    this.api.getJob(this.jobId).subscribe({
      next: (job) => {
        this.job = job;
        this.selectFirstVisiblePage();
        this.loading = false;
      },
      error: () => {
        this.error = 'Unable to load scrape results.';
        this.loading = false;
      }
    });
  }

  exportUrl(format: 'json' | 'csv' | 'md'): string {
    return this.api.exportUrl(this.jobId, format);
  }

  get allPages(): JobPayloadPage[] {
    return this.job?.payload?.pages ?? [];
  }

  get visiblePages(): JobPayloadPage[] {
    if (this.showSystemPages) {
      return this.allPages;
    }
    return this.allPages.filter((page) => !this.isSystemPage(page));
  }

  get activePage(): JobPayloadPage | null {
    if (!this.visiblePages.length) {
      return null;
    }
    return this.visiblePages.find((page) => page.url === this.selectedPageUrl) ?? this.visiblePages[0] ?? null;
  }

  get hiddenSystemPageCount(): number {
    return this.allPages.length - this.visiblePages.length;
  }

  selectPage(page: JobPayloadPage): void {
    this.selectedPageUrl = page.url;
  }

  onSystemPagesToggle(): void {
    if (!this.visiblePages.some((page) => page.url === this.selectedPageUrl)) {
      this.selectFirstVisiblePage();
    }
  }

  private selectFirstVisiblePage(): void {
    this.selectedPageUrl = this.visiblePages[0]?.url ?? '';
  }

  private isSystemPage(page: JobPayloadPage): boolean {
    const title = (page.title ?? '').toLowerCase();
    const url = page.url.toLowerCase();
    return (
      url.includes('/sitemap') ||
      url.endsWith('/robots.txt') ||
      title.includes('wikimedia error') ||
      (title.includes('error') && page.text.length < 2000)
    );
  }
}
