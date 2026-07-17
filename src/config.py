"""
config.py
Central configuration for the wedding invitation generator.
All wedding-specific values in one place.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# ----------------------------
# WEDDING DETAILS
# ----------------------------
COUPLE_NAMES = "Cindy & Fausto"
WEDDING_DATE = "2025-10-18"
WEDDING_TIME_START = "14:00:00Z"
WEDDING_TIME_END = "03:00:00Z"
WEDDING_DATE_ICS = "20251018T140000Z"
WEDDING_DATE_END_ICS = "20251019T030000Z"

LOCATION_CEREMONY = "Igreja Metodista Unida - John Wesley"
LOCATION_RECEPTION = "Salão de Festas Pingo D'Ouro"
LOCATION_FULL = f"{LOCATION_CEREMONY}, {LOCATION_RECEPTION}"

EVENT_DESCRIPTION = "Estamos muito felizes por celebrar este momento consigo."

# ----------------------------
# TEMPLATE & OUTPUT PATHS
# ----------------------------
BASE_DIR = Path(__file__).resolve().parent
TEMPLATES_DIR = BASE_DIR.parent / "templates"
OUTPUT_DIR = BASE_DIR.parent / "convites"

TEMPLATE_FILE = TEMPLATES_DIR / "convite.html"
CSS_FILE = TEMPLATES_DIR / "css" / "main.css"
LOGO_FILE = TEMPLATES_DIR / "images" / "CF_Logo_convite.png"
CALENDAR_ICON = TEMPLATES_DIR / "images" / "calendar.png"
CHURCH_ICON = TEMPLATES_DIR / "images" / "church.png"
PARTY_ICON = TEMPLATES_DIR / "images" / "glasses.png"

# ----------------------------
# PDF SETTINGS
# ----------------------------
PDF_WIDTH = 686
PDF_HEIGHT = 987

# ----------------------------
# SUPABASE
# ----------------------------
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")