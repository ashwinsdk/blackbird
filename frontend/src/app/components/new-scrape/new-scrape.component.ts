// BlackBird UI. Personal, educational, and legitimate research use only.
import { CommonModule } from '@angular/common';
import { Component } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Router } from '@angular/router';

import { ApiService } from '../../services/api.service';
import { StateService } from '../../services/state.service';

@Component({
  selector: 'app-new-scrape',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './new-scrape.component.html',
  styleUrl: './new-scrape.component.css'
})
export class NewScrapeComponent {
  url = 'https://example.com';
  depth = 2;
  schemaPrompt = '';
  strictRobots = true;
  allowExternal = true;
  useBrowser = true;
  useLlm = false;
  outputFormat: 'json' | 'markdown' = 'json';

  isSubmitting = false;
  error = '';

  constructor(
    private readonly api: ApiService,
    private readonly state: StateService,
    private readonly router: Router
  ) { }

  get previewPrompt(): string {
    if (!this.schemaPrompt.trim()) {
      return 'No schema prompt provided. Raw extraction pipeline only.';
    }
    return `Extract into ${this.outputFormat.toUpperCase()} with depth ${this.depth}: ${this.schemaPrompt}`;
  }

  submit(): void {
    this.isSubmitting = true;
    this.error = '';

    this.api
      .startScrape({
        url: this.url,
        depth: this.depth,
        schema_prompt: this.schemaPrompt || undefined,
        strict_robots: this.strictRobots,
        allow_external_links: this.allowExternal,
        use_browser: this.useBrowser,
        use_llm: this.useLlm,
        output_format: this.outputFormat
      })
      .subscribe({
        next: (response) => {
          this.state.setLatestSchema(this.schemaPrompt);
          this.state.setLatestJob(response.job_id);
          this.router.navigate(['/progress', response.job_id]);
        },
        error: () => {
          this.error = 'Failed to start scrape job. Verify backend API availability.';
          this.isSubmitting = false;
        }
      });
  }
}
