"""Utility functions for parsing Razzmatazz event pages."""

import re
import logging
from typing import List, Optional, Tuple
from datetime import datetime
from bs4 import BeautifulSoup

from models import Event
from config import BASE_URL, SPANISH_MONTHS

logger = logging.getLogger(__name__)


def parse_date_header(text: str) -> Optional[str]:
    """Parse Spanish date header to ISO format.

    Args:
        text: Date string like "Sáb.17.Ene" or "Mié.31.Dic"

    Returns:
        ISO date string like "2026-01-17" or None if parsing fails
    """
    if not text:
        return None

    # Clean up the text
    text = text.strip().lower()

    # Pattern: weekday.day.month (e.g., "sáb.17.ene")
    match = re.search(r'(\d{1,2})\.(\w+)', text)
    if not match:
        return None

    day = int(match.group(1))
    month_abbr = match.group(2).lower()[:3]

    # Get month number
    month = SPANISH_MONTHS.get(month_abbr)
    if not month:
        return None

    # Determine year - events are in the future
    current_date = datetime.now()
    year = current_date.year

    # If the date would be in the past, use next year
    try:
        event_date = datetime(year, month, day)
        if event_date < current_date:
            year += 1
            event_date = datetime(year, month, day)
    except ValueError:
        return None

    return event_date.strftime("%Y-%m-%d")


def parse_price(text: str) -> Tuple[Optional[str], Optional[str]]:
    """Extract price and note from price text.

    Args:
        text: Price string like "18€ + gastos" or "20€ (gastos incluidos)"

    Returns:
        Tuple of (price, price_note)
    """
    if not text:
        return None, None

    text = text.strip()

    # Extract price (number followed by €)
    price_match = re.search(r'([\d.,]+)\s*€', text)
    price = f"{price_match.group(1)}€" if price_match else None

    # Extract note
    note = None
    if '+ gastos' in text.lower():
        note = "+ gastos"
    elif 'gastos incluidos' in text.lower():
        note = "(gastos incluidos)"

    return price, note


def parse_time(text: str) -> Optional[str]:
    """Extract time from text.

    Args:
        text: Time string like "20:00 H" or "19:30"

    Returns:
        Time string like "20:00" or None
    """
    if not text:
        return None

    match = re.search(r'(\d{1,2}:\d{2})', text)
    return match.group(1) if match else None


def parse_events(html: str) -> List[Event]:
    """Parse all events from the fully-loaded HTML.

    Args:
        html: Full HTML content with all events loaded

    Returns:
        List of Event objects
    """
    soup = BeautifulSoup(html, 'lxml')
    events = []

    # Find main content area
    main = soup.select_one('main')
    if not main:
        logger.warning("Could not find main content area")
        return events

    # Find all date group articles (top-level articles in main)
    date_groups = main.select('article')

    current_date = None

    for date_group in date_groups:
        # Check if this is a date header group (has h2 with date)
        date_heading = date_group.select_one('h2')
        if date_heading:
            date_text = date_heading.get_text(strip=True)
            parsed_date = parse_date_header(date_text)
            if parsed_date:
                current_date = parsed_date

        # Find nested event articles
        event_cards = date_group.select('article')

        for card in event_cards:
            try:
                event = parse_event_card(card, current_date)
                if event:
                    events.append(event)
            except Exception as e:
                logger.warning(f"Error parsing event card: {e}")
                continue

    # Deduplicate events by URL
    seen_urls = set()
    unique_events = []
    for event in events:
        if event.url not in seen_urls:
            seen_urls.add(event.url)
            unique_events.append(event)

    logger.info(f"Parsed {len(unique_events)} unique events")
    return unique_events


def parse_event_card(card, current_date: Optional[str]) -> Optional[Event]:
    """Parse a single event card.

    Args:
        card: BeautifulSoup element for the event card
        current_date: Current date context from date header

    Returns:
        Event object or None if parsing fails
    """
    # Find the main event link
    event_link = card.select_one('a[href*="/agenda/"]')
    if not event_link:
        return None

    href = event_link.get('href', '')
    if not href or '/agenda/' not in href:
        return None

    # Build full URL
    if href.startswith('/'):
        url = BASE_URL + href
    else:
        url = href

    # Extract title from h3
    title_elem = card.select_one('h3')
    title = title_elem.get_text(strip=True) if title_elem else ""

    if not title:
        # Try to get title from image alt
        img = card.select_one('img')
        if img:
            title = img.get('alt', '')

    if not title:
        return None

    # Extract event type and venue from tag divs
    event_type = ""
    venue = ""
    room = None

    # Look for the info section with tags
    info_divs = card.select('div > div > div')
    for div in info_divs:
        text = div.get_text(strip=True)
        if text in ['Conciertos', 'Club']:
            event_type = text
        elif text.startswith('Sala ') or text == 'RazzClub':
            venue = text
        elif text in ['Human', 'Fuego', 'La Grande', 'El Sucio', 'La Shady',
                      'The Rave', 'Main de hits', 'Perreo Room', 'Karaoke Room',
                      'La Electrónica', 'El Dirty', 'Mandanga']:
            if not room:
                room = text
            elif not venue:
                venue = text

    # Extract time
    time_str = None
    card_text = card.get_text(' ', strip=True)

    # Look for time patterns
    time_match = re.search(r'(?:Apertura de puertas|Horario)\s*(\d{1,2}:\d{2})\s*H', card_text)
    if time_match:
        time_str = time_match.group(1)
    else:
        # Fallback: look for any time pattern
        time_match = re.search(r'(\d{1,2}:\d{2})\s*H', card_text)
        if time_match:
            time_str = time_match.group(1)

    # Extract price
    price = None
    price_note = None

    price_match = re.search(r'([\d.,]+)€', card_text)
    if price_match:
        price = f"{price_match.group(1)}€"

    if '+ gastos' in card_text.lower():
        price_note = "+ gastos"
    elif 'gastos incluidos' in card_text.lower():
        price_note = "(gastos incluidos)"

    # Extract ticket URL
    ticket_url = None
    ticket_links = card.select('a[href]')
    for link in ticket_links:
        link_href = link.get('href', '')
        link_text = link.get_text(strip=True).lower()
        # Skip internal agenda links
        if '/agenda/' in link_href:
            continue
        if 'entradas' in link_text or link_href.startswith('http'):
            ticket_url = link_href
            break

    # Extract status
    status = None
    if 'sold out' in card_text.lower():
        status = "Sold out"
    elif 'cancelado' in card_text.lower():
        status = "Cancelado"

    # Extract image URL
    image_url = None
    img = card.select_one('img')
    if img:
        image_url = img.get('src', '')
        if image_url and not image_url.startswith('http'):
            image_url = BASE_URL + image_url

    # Try to extract date from URL if not available from context
    event_date = current_date
    if not event_date:
        # Try to parse date from URL like /agenda/17-01-2026-los-deltonos/
        date_match = re.search(r'/agenda/(\d{2})-(\d{2})-(\d{4})', href)
        if date_match:
            day, month, year = date_match.groups()
            event_date = f"{year}-{month}-{day}"
        else:
            # Alternative format: /agenda/2026-01-17-xxx
            date_match = re.search(r'/agenda/(\d{4})-(\d{2})-(\d{2})', href)
            if date_match:
                year, month, day = date_match.groups()
                event_date = f"{year}-{month}-{day}"

    return Event(
        url=url,
        title=title,
        date=event_date or "",
        event_type=event_type,
        venue=venue,
        room=room,
        time=time_str,
        price=price,
        price_note=price_note,
        ticket_url=ticket_url,
        status=status,
        image_url=image_url
    )
