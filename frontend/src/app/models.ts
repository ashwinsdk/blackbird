// BlackBird UI. Personal, educational, and legitimate research use only.
export interface ScrapeRequest {
  url: string;
  depth: number;
  schema_prompt?: string;
  strict_robots?: boolean;
  allow_external_links: boolean;
  use_browser: boolean;
  use_llm: boolean;
  output_format: 'json' | 'markdown';
}

export interface JobListItem {
  id: string;
  input_url: string;
  status: 'queued' | 'running' | 'completed' | 'failed';
  error?: string;
  created_at: string;
  updated_at: string;
}

export interface JobProgress {
  pages_crawled: number;
  queue_size: number;
  visited: number;
  memory_used_gb: number;
  status: string;
  error?: string;
}

export interface JobPayloadPage {
  url: string;
  title?: string;
  markdown: string;
  text: string;
  metadata: Record<string, string>;
  images: Array<{ url: string; alt_text?: string }>;
  tables: Array<{ rows: string[][] }>;
  comments: string[];
  related_links: string[];
  crawl_depth: number;
}

export interface JobPayload {
  pages: JobPayloadPage[];
  llm_output?: unknown;
  summary: {
    pages_crawled: number;
    started_at: string;
    finished_at: string;
    memory_peak_gb: number;
  };
}

export interface JobDetail extends JobListItem {
  payload?: JobPayload;
}
