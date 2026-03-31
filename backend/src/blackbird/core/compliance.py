"""Compliance guards for BlackBird. Personal, educational, and legitimate research use only."""

import asyncio
import random
import urllib.parse
import urllib.robotparser
from collections.abc import Iterable
from xml.etree import ElementTree

import certifi
import requests

USER_AGENTS = [
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_6) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_6) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36",
]


class ComplianceManager:
    def __init__(self, min_delay_seconds: int, max_delay_seconds: int) -> None:
        self.min_delay_seconds = min_delay_seconds
        self.max_delay_seconds = max_delay_seconds
        self._robots_cache: dict[str, urllib.robotparser.RobotFileParser] = {}

    async def polite_delay(self) -> None:
        delay = random.uniform(self.min_delay_seconds, self.max_delay_seconds)
        await asyncio.sleep(delay)

    def choose_user_agent(self) -> str:
        return random.choice(USER_AGENTS)

    def can_fetch(self, url: str, strict_robots: bool, user_agent: str) -> bool:
        if not strict_robots:
            return True
        parsed = urllib.parse.urlparse(url)
        robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"
        parser = self._robots_cache.get(robots_url)
        if parser is None:
            parser = self._load_robots_parser(robots_url, user_agent)
            if parser is None:
                return False
        return parser.can_fetch(user_agent, url)

    def discover_sitemaps(self, url: str) -> list[str]:
        parsed = urllib.parse.urlparse(url)
        robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"
        parser = self._robots_cache.get(robots_url)
        if parser is None:
            return []
        return parser.site_maps() or []

    def sitemap_page_urls(
        self,
        sitemap_url: str,
        user_agent: str,
        *,
        allow_external_links: bool,
        base_netloc: str,
        max_urls: int = 150,
    ) -> list[str]:
        """Resolve sitemap XML into crawlable page URLs.

        This avoids crawling sitemap endpoints themselves as regular content pages.
        """
        urls: list[str] = []
        visited_maps: set[str] = set()
        queue = [sitemap_url]

        while queue and len(urls) < max_urls:
            current_map = queue.pop(0)
            if current_map in visited_maps:
                continue
            visited_maps.add(current_map)

            xml_text = self._fetch_text(current_map, user_agent)
            if not xml_text:
                continue

            for loc in self._extract_sitemap_locations(xml_text):
                parsed = urllib.parse.urlparse(loc)
                if parsed.scheme not in {"http", "https"}:
                    continue

                # Nested sitemap index entries.
                if parsed.path.endswith(".xml"):
                    if loc not in visited_maps:
                        queue.append(loc)
                    continue

                if not allow_external_links and parsed.netloc != base_netloc:
                    continue

                urls.append(loc)
                if len(urls) >= max_urls:
                    break

        return list(dict.fromkeys(urls))

    def _load_robots_parser(self, robots_url: str, user_agent: str) -> urllib.robotparser.RobotFileParser | None:
        parser = urllib.robotparser.RobotFileParser()
        try:
            robots_text = self._fetch_text(robots_url, user_agent)
            if not robots_text:
                return None
            parser.parse(robots_text.splitlines())
            self._robots_cache[robots_url] = parser
            return parser
        except Exception:
            return None

    def _fetch_text(self, url: str, user_agent: str, timeout_seconds: int = 15) -> str | None:
        try:
            response = requests.get(
                url,
                headers={"User-Agent": user_agent},
                timeout=timeout_seconds,
                verify=certifi.where(),
            )
            if response.status_code >= 400:
                return None
            return response.text
        except Exception:
            return None

    def _extract_sitemap_locations(self, xml_text: str) -> list[str]:
        try:
            root = ElementTree.fromstring(xml_text)
        except ElementTree.ParseError:
            return []

        locations: list[str] = []
        for node in root.findall(".//{*}loc"):
            if node.text:
                value = node.text.strip()
                if value:
                    locations.append(value)
        return locations


def normalize_links(base_url: str, links: Iterable[str], allow_external_links: bool) -> list[str]:
    parsed_base = urllib.parse.urlparse(base_url)
    normalized: list[str] = []
    for link in links:
        candidate = urllib.parse.urljoin(base_url, link)
        parsed_candidate = urllib.parse.urlparse(candidate)
        if parsed_candidate.scheme not in {"http", "https"}:
            continue
        if not allow_external_links and parsed_candidate.netloc != parsed_base.netloc:
            continue
        normalized.append(candidate)
    return list(dict.fromkeys(normalized))
