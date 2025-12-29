"""Configuration constants for Razzmatazz scraper."""

import os

# ScrapingAnt API configuration
SCRAPINGANT_API_URL = "https://api.scrapingant.com/v2/general"
SCRAPINGANT_API_KEY = os.environ.get("SCRAPINGANT_API_KEY", "")

# Target URL
BASE_URL = "https://www.salarazzmatazz.com"
AGENDA_URL = f"{BASE_URL}/agenda/"

# JavaScript snippet to load all events (clicks "Load more" until exhausted)
# This runs in the browser context via ScrapingAnt
JS_LOAD_ALL_EVENTS = """
async function loadAllEvents() {
    const delay = ms => new Promise(r => setTimeout(r, ms));
    let clicks = 0;
    const maxClicks = 100;

    while (clicks < maxClicks) {
        const loadMoreBtn = document.evaluate(
            "//button[contains(., 'Load more')]",
            document, null, XPathResult.FIRST_ORDERED_NODE_TYPE, null
        ).singleNodeValue;

        if (!loadMoreBtn || loadMoreBtn.style.display === 'none') break;

        loadMoreBtn.click();
        await delay(300);
        clicks++;
    }

    await delay(500);
    return document.documentElement.outerHTML;
}
await loadAllEvents();
"""

# Spanish month abbreviations to month numbers
SPANISH_MONTHS = {
    'ene': 1, 'feb': 2, 'mar': 3, 'abr': 4,
    'may': 5, 'jun': 6, 'jul': 7, 'ago': 8,
    'sep': 9, 'oct': 10, 'nov': 11, 'dic': 12
}

# Spanish weekday abbreviations (for reference)
SPANISH_WEEKDAYS = ['lun', 'mar', 'mié', 'jue', 'vie', 'sáb', 'dom']

# Request settings
REQUEST_TIMEOUT = 120  # seconds (longer timeout for JS execution)
MAX_RETRIES = 3
RETRY_DELAY = 5  # seconds