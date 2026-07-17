"""
utils.py
Shared utility functions for the wedding invitation generator.
QR codes, calendar links, ICS files, and name formatting.
"""

import re
from pathlib import Path
from datetime import datetime
import qrcode
from qrcode.image.pil import PilImage
from PIL import Image

from src.config import (
    COUPLE_NAMES,
    WEDDING_DATE,
    WEDDING_DATE_ICS,
    WEDDING_DATE_END_ICS,
    LOCATION_CEREMONY,
    LOCATION_RECEPTION,
    LOCATION_FULL,
    EVENT_DESCRIPTION,
)


def safe_folder_name(name: str) -> str:
    """Sanitize a name for use as a filesystem folder name."""
    name = name.strip()
    name = re.sub(r"\s+", "_", name, flags=re.UNICODE)
    name = re.sub(r"[^\w\-À-ÖØ-öø-ÿ]", "", name, flags=re.UNICODE)
    return name or "guest"


def to_file_uri(p: Path) -> str:
    """Convert a Path to a file URI for browser use."""
    return p.resolve().as_uri()


def generate_calendar_link(guest_name: str) -> str:
    """Build a Google Calendar link for the wedding."""
    base_url = "https://calendar.google.com/calendar/render?action=TEMPLATE"
    title = f"Casamento {COUPLE_NAMES} - Convidado: {guest_name}"
    dates = f"{WEDDING_DATE_ICS}/{WEDDING_DATE_END_ICS}"
    details = EVENT_DESCRIPTION
    location = LOCATION_CEREMONY

    return (
        f"{base_url}"
        f"&text={title.replace(' ', '+')}"
        f"&dates={dates}"
        f"&details={details.replace(' ', '+')}"
        f"&location={location.replace(' ', '+')}"
    )


def generate_ics_content(guest_name: str) -> str:
    """Generate an .ics calendar file for the wedding."""
    uid = f"{WEDDING_DATE}-{COUPLE_NAMES.replace(' ', '-').lower()}@example.com"
    dtstamp = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
    return f"""BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//{COUPLE_NAMES} Wedding//EN
CALSCALE:GREGORIAN
BEGIN:VEVENT
UID:{uid}
DTSTAMP:{dtstamp}
SUMMARY:Casamento {COUPLE_NAMES}
DTSTART:{WEDDING_DATE_ICS}
DTEND:{WEDDING_DATE_END_ICS}
LOCATION:{LOCATION_FULL}
DESCRIPTION:{EVENT_DESCRIPTION}
END:VEVENT
END:VCALENDAR
"""


def generate_transparent_qr(text: str, output_path: Path):
    """Generate a QR code with transparent background and save as PNG."""
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=10,
        border=4,
    )
    qr.add_data(text)
    qr.make(fit=True)

    img = qr.make_image(
        fill_color="black",
        back_color="white",
        image_factory=PilImage,
    ).convert("RGBA")

    datas = img.getdata()
    new_data = []
    for item in datas:
        if item[0] > 200 and item[1] > 200 and item[2] > 200:
            new_data.append((255, 255, 255, 0))
        else:
            new_data.append(item)
    img.putdata(new_data)
    img.save(output_path, "PNG")


def format_guest_name(name: str, companion: str) -> str:
    """
    Format guest name with companion.
    If both share the same surname, show it once at the end.

    Examples:
        "Frank Thomas" + "Alina Thomas" → "Frank e Alina Thomas"
        "Pedro Silva" + "Maria Costa"  → "Pedro Silva e Maria Costa"
    """
    if not companion or not companion.strip():
        return name.strip()

    name = name.strip()
    companion = companion.strip()
    name_parts = name.split()
    companion_parts = companion.split()

    if not name_parts or not companion_parts:
        return f"{name} e {companion}"

    surname_name = name_parts[-1]
    surname_companion = companion_parts[-1]

    if surname_name.lower() == surname_companion.lower():
        first_name = " ".join(name_parts[:-1]) or name_parts[0]
        first_companion = " ".join(companion_parts[:-1]) or companion_parts[0]

        if surname_companion.lower() in companion.lower().split():
            return f"{first_name} e {first_companion} {surname_name}".strip()
        else:
            return f"{first_name} e {companion} {surname_name}".strip()
    else:
        return f"{name} e {companion}"