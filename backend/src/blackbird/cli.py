"""CLI for BlackBird. Personal, educational, and legitimate research use only."""

import asyncio
import json
from pathlib import Path

import typer
from rich import print
from rich.console import Console

from blackbird.core.config import get_settings
from blackbird.core.models import ScrapeRequest
from blackbird.services.crawler import CrawlOrchestrator

app = typer.Typer(help="BlackBird local-first web scraper")
console = Console()


@app.command()
def scrape(
    url: str = typer.Argument(..., help="Target URL to scrape."),
    depth: int = typer.Option(2, min=1, max=5, help="Recursive crawl depth."),
    schema: str | None = typer.Option(None, "--schema", help="Natural-language or JSON schema prompt."),
    output: str = typer.Option("json", "--output", help="Output format: json or markdown."),
    use_llm: bool = typer.Option(False, "--use-llm", help="Enable local Ollama-based extraction."),
    no_browser: bool = typer.Option(False, "--no-browser", help="Use requests+BeautifulSoup only."),
    output_file: Path | None = typer.Option(None, "--output-file", help="Optional output file path."),
) -> None:
    settings = get_settings()
    orchestrator = CrawlOrchestrator(settings)

    request = ScrapeRequest(
        url=url,
        depth=depth,
        schema_prompt=schema,
        output_format="markdown" if output.lower() == "markdown" else "json",
        use_llm=use_llm,
        use_browser=not no_browser,
    )

    async def run() -> dict:
        return await orchestrator.scrape(request)

    result = asyncio.run(run())

    if output.lower() == "markdown":
        md = "\n\n".join(page["markdown"] for page in result.get("pages", []))
        if output_file:
            output_file.write_text(md, encoding="utf-8")
            console.print(f"Saved markdown to {output_file}")
        else:
            print(md)
        return

    serialized = json.dumps(result, ensure_ascii=False, indent=2)
    if output_file:
        output_file.write_text(serialized, encoding="utf-8")
        console.print(f"Saved JSON to {output_file}")
    else:
        print(serialized)


@app.command()
def history(limit: int = typer.Option(20, min=1, max=200)) -> None:
    console.print(
        "Use the API endpoint /api/history for persistent job history. "
        "CLI history is served via backend storage and UI."
    )


if __name__ == "__main__":
    app()
