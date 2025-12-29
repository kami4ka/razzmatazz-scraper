"""Main scraper class for Razzmatazz events."""

import base64
import logging
import time
from typing import List, Optional

import requests

from config import (
    SCRAPINGANT_API_URL,
    AGENDA_URL,
    JS_LOAD_ALL_EVENTS,
    REQUEST_TIMEOUT,
    MAX_RETRIES,
    RETRY_DELAY,
)
from models import Event
from utils import parse_events

logger = logging.getLogger(__name__)


class RazzmatazzScraper:
    """Scraper for Sala Razzmatazz event listings."""

    def __init__(self, api_key: str):
        """Initialize scraper with ScrapingAnt API key.

        Args:
            api_key: ScrapingAnt API key
        """
        self.api_key = api_key

    def _build_js_snippet(self) -> str:
        """Build base64-encoded JavaScript snippet.

        Returns:
            Base64-encoded JS code for loading all events
        """
        return base64.b64encode(JS_LOAD_ALL_EVENTS.encode()).decode()

    def _fetch_page(self, url: str, use_js: bool = True) -> Optional[str]:
        """Fetch page using ScrapingAnt API.

        Args:
            url: URL to fetch
            use_js: Whether to use JavaScript rendering and snippet

        Returns:
            HTML content or None on failure
        """
        params = {
            "url": url,
            "x-api-key": self.api_key,
            "browser": "true",
        }

        if use_js:
            params["js_snippet"] = self._build_js_snippet()

        for attempt in range(MAX_RETRIES):
            try:
                logger.info(f"Fetching {url} (attempt {attempt + 1}/{MAX_RETRIES})")

                response = requests.get(
                    SCRAPINGANT_API_URL,
                    params=params,
                    timeout=REQUEST_TIMEOUT
                )

                if response.status_code == 200:
                    html = response.text
                    logger.info(f"Successfully fetched page ({len(html)} bytes)")
                    return html

                elif response.status_code == 429:
                    logger.warning("Rate limited, waiting before retry...")
                    time.sleep(RETRY_DELAY * (attempt + 1))

                else:
                    logger.error(f"HTTP {response.status_code}: {response.text[:200]}")

            except requests.exceptions.Timeout:
                logger.warning(f"Request timeout on attempt {attempt + 1}")
            except requests.exceptions.RequestException as e:
                logger.error(f"Request error: {e}")

            if attempt < MAX_RETRIES - 1:
                time.sleep(RETRY_DELAY)

        return None

    def fetch_all_events_html(self) -> Optional[str]:
        """Fetch the agenda page with all events loaded.

        Uses JavaScript snippet to click "Load more" until all events are visible.

        Returns:
            Full HTML content with all events or None on failure
        """
        logger.info("Fetching agenda page with all events...")
        return self._fetch_page(AGENDA_URL, use_js=True)

    def scrape(self, limit: Optional[int] = None) -> List[Event]:
        """Scrape all events from Razzmatazz agenda.

        Args:
            limit: Optional maximum number of events to return

        Returns:
            List of Event objects
        """
        # Fetch HTML with all events loaded (single API call)
        html = self.fetch_all_events_html()

        if not html:
            logger.error("Failed to fetch agenda page")
            return []

        # Parse events from HTML
        events = parse_events(html)

        # Apply limit if specified
        if limit and limit > 0:
            events = events[:limit]

        logger.info(f"Scraped {len(events)} events")
        return events
