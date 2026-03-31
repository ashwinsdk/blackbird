// BlackBird UI. Personal, educational, and legitimate research use only.
import { CommonModule } from '@angular/common';
import { Component, OnInit } from '@angular/core';
import { RouterLink } from '@angular/router';

import { ApiService } from '../../services/api.service';
import { JobListItem } from '../../models';

@Component({
  selector: 'app-dashboard',
  standalone: true,
  imports: [CommonModule, RouterLink],
  templateUrl: './dashboard.component.html',
  styleUrl: './dashboard.component.css'
})
export class DashboardComponent implements OnInit {
  loading = true;
  error = '';
  recent: JobListItem[] = [];

  constructor(private readonly api: ApiService) { }

  ngOnInit(): void {
    this.api.history(8).subscribe({
      next: (items) => {
        this.recent = items;
        this.loading = false;
      },
      error: () => {
        this.error = 'Failed to load recent scrapes. Ensure backend is running on 8000.';
        this.loading = false;
      }
    });
  }

  countByStatus(status: JobListItem['status']): number {
    return this.recent.filter((job) => job.status === status).length;
  }
}
