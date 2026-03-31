// BlackBird UI. Personal, educational, and legitimate research use only.
import { CommonModule } from '@angular/common';
import { Component, OnInit } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';

import { JobListItem } from '../../models';
import { ApiService } from '../../services/api.service';

@Component({
  selector: 'app-history',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterLink],
  templateUrl: './history.component.html',
  styleUrl: './history.component.css'
})
export class HistoryComponent implements OnInit {
  loading = true;
  jobs: JobListItem[] = [];
  filtered: JobListItem[] = [];
  query = '';
  statusFilter: 'all' | JobListItem['status'] = 'all';

  constructor(private readonly api: ApiService) { }

  ngOnInit(): void {
    this.reload();
  }

  reload(): void {
    this.loading = true;
    this.api.history(120).subscribe({
      next: (jobs) => {
        this.jobs = jobs;
        this.applyFilters();
        this.loading = false;
      },
      error: () => {
        this.loading = false;
      }
    });
  }

  applyFilters(): void {
    const q = this.query.toLowerCase().trim();
    this.filtered = this.jobs.filter((job) => {
      const statusOk = this.statusFilter === 'all' ? true : job.status === this.statusFilter;
      const textOk = q
        ? job.input_url.toLowerCase().indexOf(q) >= 0 || job.id.toLowerCase().indexOf(q) >= 0
        : true;
      return statusOk && textOk;
    });
  }

  runSearch(): void {
    if (!this.query.trim()) {
      this.applyFilters();
      return;
    }

    this.loading = true;
    this.api.searchHistory(this.query).subscribe({
      next: (jobs) => {
        this.filtered = this.statusFilter === 'all' ? jobs : jobs.filter((job) => job.status === this.statusFilter);
        this.loading = false;
      },
      error: () => {
        this.loading = false;
      }
    });
  }
}
