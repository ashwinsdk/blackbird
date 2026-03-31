// BlackBird UI. Personal, educational, and legitimate research use only.
import { Routes } from '@angular/router';

import { DashboardComponent } from './components/dashboard/dashboard.component';
import { HistoryComponent } from './components/history/history.component';
import { NewScrapeComponent } from './components/new-scrape/new-scrape.component';
import { ProgressComponent } from './components/progress/progress.component';
import { ResultsComponent } from './components/results/results.component';

export const routes: Routes = [
  { path: '', component: DashboardComponent },
  { path: 'new-scrape', component: NewScrapeComponent },
  { path: 'progress/:id', component: ProgressComponent },
  { path: 'results/:id', component: ResultsComponent },
  { path: 'history', component: HistoryComponent },
  { path: '**', redirectTo: '' }
];
