# Razzmatazz Scraper

A Python scraper for extracting event listings from [Sala Razzmatazz](https://www.salarazzmatazz.com/agenda/), Barcelona's iconic concert and club venue.

## Features

- Scrape all concert and club events from Razzmatazz agenda
- Extracts 360+ events in a single API call using JavaScript automation
- Export to CSV format
- Comprehensive event data extraction including prices, times, and ticket URLs

## Installation

```bash
# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

## Configuration

### Getting a ScrapingAnt API Key

This scraper uses the [ScrapingAnt API](https://scrapingant.com/) for JavaScript rendering and page automation.

1. Sign up for a free account at [https://app.scrapingant.com/signup](https://app.scrapingant.com/signup)
2. Get your API key from the dashboard
3. The free tier includes 10,000 API credits

**Note:** The free plan has a concurrency limit of 1 thread. For parallel scraping, consider upgrading to a paid plan.

### Setting the API Key

Set your ScrapingAnt API key as an environment variable:

```bash
export SCRAPINGANT_API_KEY="your_api_key_here"
```

Or pass it directly via command line:

```bash
python main.py --api-key "your_api_key_here"
```

## Usage

### Basic Usage

```bash
# Scrape all events (uses single API call)
python main.py

# Scrape to custom output file
python main.py --output razzmatazz_events.csv

# Limit number of events
python main.py --limit 50

# Verbose logging
python main.py -v
```

## Command Line Options

| Option | Short | Description |
|--------|-------|-------------|
| `--output` | `-o` | Output CSV file path (default: events.csv) |
| `--api-key` | `-k` | ScrapingAnt API key |
| `--limit` | | Maximum number of events to scrape |
| `--verbose` | `-v` | Enable verbose logging |

## Output Fields

| Field | Description |
|-------|-------------|
| url | Event detail page URL |
| title | Event/artist name |
| date | Event date (YYYY-MM-DD) |
| event_type | "Conciertos" or "Club" |
| venue | Room name (Sala 1, Sala 2, etc.) |
| room | Sub-room/area (Human, Fuego, etc.) |
| time | Door opening time |
| price | Ticket price |
| price_note | Price details (gastos incluidos, etc.) |
| ticket_url | External ticket purchase URL |
| status | "Sold out", "Cancelado", or empty |
| image_url | Event poster image URL |
| date_scraped | Scraping timestamp |

## Project Structure

```
RazzmatazzScraper/
├── main.py           # CLI entry point
├── scraper.py        # Main scraper class
├── models.py         # Event data model
├── utils.py          # Parsing utilities
├── config.py         # Configuration constants
├── requirements.txt  # Python dependencies
└── README.md         # This file
```

## How It Works

The scraper uses a JavaScript snippet executed via ScrapingAnt to:
1. Load the agenda page
2. Automatically click "Load more" button until all events are visible
3. Return the fully-loaded HTML
4. Parse all events from the DOM

This approach extracts **all events in a single API call**, minimizing API credit usage.

## Requirements

- Python 3.8+
- ScrapingAnt API key

## License

MIT License
