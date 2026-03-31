// BlackBird UI. Personal, educational, and legitimate research use only.
import { CommonModule } from '@angular/common';
import { Component } from '@angular/core';
import { RouterLink, RouterLinkActive, RouterOutlet } from '@angular/router';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [CommonModule, RouterOutlet, RouterLink, RouterLinkActive],
  templateUrl: './app.component.html',
  styleUrl: './app.component.css'
})
export class AppComponent {
  nav = [
    { label: 'Dashboard', href: '/' },
    { label: 'New Scrape', href: '/new-scrape' },
    { label: 'History', href: '/history' }
  ];
}
