"""Crawling orchestration for BlackBird. Personal, educational, and legitimate research use only."""

import asyncio
import urllib.parse
from collections import deque
from datetime import datetime, timezone
from typing import Any, Awaitable, Callable

from blackbird.core.compliance import ComplianceManager, normalize_links
from blackbird.core.config import Settings
from blackbird.core.models import ScrapePayload, ScrapeRequest, ScrapeSummary
from blackbird.services.fetchers import fetch_with_playwright, fetch_with_requests
from blackbird.services.llm import OllamaExtractor
from blackbird.services.monitor import ResourceMonitor
from blackbird.services.parser import parse_html


class CrawlOrchestrator:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.compliance = ComplianceManager(settings.min_delay_seconds, settings.max_delay_seconds)
        self.monitor = ResourceMonitor(settings.memory_soft_limit_gb)
        self.ollama = OllamaExtractor(settings.ollama_base_url, settings.ollama_model)

    async def scrape(
        self,
        request: ScrapeRequest,
        progress_hook: Callable[[dict[str, Any]], Awaitable[None]] | None = None,
    ) -> dict[str, Any]:
        started_at = datetime.now(tz=timezone.utc)
        user_agent = self.compliance.choose_user_agent()
        strict_robots = request.strict_robots if request.strict_robots is not None else self.settings.strict_robots

        visited: set[str] = set()
        queue = deque([(str(request.url), 1)])
        pages: list[dict[str, Any]] = []

        while queue and len(pages) < self.settings.max_pages_per_job:
            if self.monitor.should_throttle():
                await asyncio.sleep(2.5)

            url, depth = queue.popleft()
            if url in visited or depth > request.depth:
                continue

            if not self.compliance.can_fetch(url, strict_robots, user_agent):
                visited.add(url)
                continue

            visited.add(url)
            await self.compliance.polite_delay()

            html_payload: dict[str, str] | None = None
            fetch_error: str | None = None

            if request.use_browser:
                try:
                    html_payload = await fetch_with_playwright(
                        url,
                        user_agent=user_agent,
                        timeout_ms=self.settings.request_timeout_ms,
                        headless=self.settings.headless,
                    )
                except Exception as browser_exc:
                    try:
                        html_payload = await asyncio.to_thread(
                            fetch_with_requests,
                            url,
                            user_agent,
                            self.settings.request_timeout_ms,
                        )
                    except Exception as requests_exc:
                        fetch_error = f"browser={browser_exc}; requests={requests_exc}"
            else:
                try:
                    html_payload = await asyncio.to_thread(
                        fetch_with_requests,
                        url,
                        user_agent,
                        self.settings.request_timeout_ms,
                    )
                except Exception as requests_exc:
                    try:
                        html_payload = await fetch_with_playwright(
                            url,
                            user_agent=user_agent,
                            timeout_ms=self.settings.request_timeout_ms,
                            headless=self.settings.headless,
                        )
                    except Exception as browser_exc:
                        fetch_error = f"requests={requests_exc}; browser={browser_exc}"

            if html_payload is None:
                if progress_hook:
                    await progress_hook(
                        {
                            "pages_crawled": len(pages),
                            "queue_size": len(queue),
                            "visited": len(visited),
                            "memory_used_gb": round(self.monitor.memory_used_gb(), 2),
                            "last_error": fetch_error,
                        }
                    )
                continue

            parsed = parse_html(url=url, html=html_payload["html"], fallback_title=html_payload.get("title", ""))
            page_result = {
                "url": url,
                "title": parsed["title"],
                "text": parsed["text"],
                "markdown": parsed["markdown"],
                "metadata": parsed["metadata"],
                "images": parsed["images"],
                "tables": parsed["tables"],
                "comments": parsed["comments"],
                "related_links": parsed["links"],
                "crawl_depth": depth,
            }
            pages.append(page_result)

            discovered = normalize_links(
                url,
                parsed["links"],
                allow_external_links=request.allow_external_links,
            )
            for link in discovered:
                if link not in visited:
                    queue.append((link, depth + 1))

            if depth == 1:
                for sitemap in self.compliance.discover_sitemaps(url):
                    for sitemap_page in self.compliance.sitemap_page_urls(
                        sitemap,
                        user_agent,
                        allow_external_links=request.allow_external_links,
                        base_netloc=urllib.parse.urlparse(url).netloc,
                    ):
                        if sitemap_page not in visited:
                            queue.append((sitemap_page, depth + 1))

            if progress_hook:
                await progress_hook(
                    {
                        "pages_crawled": len(pages),
                        "queue_size": len(queue),
                        "visited": len(visited),
                        "memory_used_gb": round(self.monitor.memory_used_gb(), 2),
                    }
                )

        llm_output = None
        if request.use_llm and request.schema_prompt and pages:
            joined_markdown = "\n\n".join(p["markdown"][:6000] for p in pages)
            llm_output = await self.ollama.extract(joined_markdown, request.schema_prompt)

        finished_at = datetime.now(tz=timezone.utc)
        payload = ScrapePayload(
            pages=pages,
            summary=ScrapeSummary(
                pages_crawled=len(pages),
                started_at=started_at,
                finished_at=finished_at,
                memory_peak_gb=round(self.monitor.peak_gb, 2),
            ),
            llm_output=llm_output,
        )
        return payload.model_dump(mode="json")
