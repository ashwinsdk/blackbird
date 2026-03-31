"""Page fetch implementations for BlackBird. Personal, educational, and legitimate research use only."""

import asyncio

import certifi
import requests
from playwright.async_api import async_playwright


async def fetch_with_playwright(
    url: str,
    user_agent: str,
    timeout_ms: int,
    headless: bool,
) -> dict[str, str]:
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(headless=headless)
        context = await browser.new_context(user_agent=user_agent)
        page = await context.new_page()
        await page.goto(url, wait_until="networkidle", timeout=timeout_ms)

        # Lightweight human-like scrolling improves dynamic content rendering.
        for _ in range(4):
            await page.mouse.wheel(0, 700)
            await asyncio.sleep(0.2)

        html = await page.content()
        title = await page.title()
        await context.close()
        await browser.close()
        return {"url": url, "title": title, "html": html}


def fetch_with_requests(url: str, user_agent: str, timeout_ms: int) -> dict[str, str]:
    response = requests.get(
        url,
        timeout=max(3, timeout_ms // 1000),
        headers={"User-Agent": user_agent},
        verify=certifi.where(),
    )
    response.raise_for_status()
    return {"url": url, "title": "", "html": response.text}
