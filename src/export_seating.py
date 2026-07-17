from supabase import create_client, Client
import csv
from pathlib import Path
from dotenv import load_dotenv
from collections import Counter
import os

# -----------------------------
# Configuration
# -----------------------------

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

OUTPUT_FILE = Path("data/wedding_seating_export.csv")


# -----------------------------
# Helpers
# -----------------------------
def split_name(full_name: str):
    """Split full name into first and last name."""
    if not full_name:
        return "", ""
    parts = full_name.strip().split()
    first = parts[0]
    last = parts[-1] if len(parts) > 1 else ""
    return first, last


def format_side(host: str):
    """Convert host to Bride or Groom side."""
    if not host:
        return ""
    host = host.lower()
    if "noiva" in host:
        return "Bride"
    if "noivo" in host:
        return "Groom"
    return host.capitalize()


def infer_family(last_name: str, known_families: dict):
    """If a last name appears multiple times, treat it as a family name."""
    return last_name if known_families.get(last_name, 0) > 1 else ""


# -----------------------------
# Export
# -----------------------------
def export_guests():
    print("Fetching guests...\n")
    response = supabase.table("guests").select("*").execute()
    if not response.data:
        print("No guests found.")
        return

    guests = response.data

    # Detect frequent last names (for Family column)
    all_last_names = []
    for g in guests:
        _, last = split_name(g.get("nome", ""))
        all_last_names.append(last)
        if g.get("acompanhante"):
            _, last_a = split_name(g.get("acompanhante"))
            all_last_names.append(last_a or last)
    family_counts = Counter(all_last_names)

    rows = []

    for g in guests:
        name = g.get("nome", "").strip()
        companion = g.get("acompanhante", "").strip()
        host = g.get("host", "")
        check_in = str(g.get("check_in")).lower() == "true"

        first, last = split_name(name)
        side = format_side(host)
        family = infer_family(last, family_counts)
        rsvp = "Yes" if check_in else "No"

        # Main guest
        rows.append({
            "First name": first,
            "Last name": last,
            "Family": family,
            "Who Is": "Guest",
            "Side": side,
            "Sex": "",
            "Age": "Adult",
            "RSVP": rsvp,
        })

        # Companion
        if companion:
            c_first, _ = split_name(companion)
            comp_name = f"{first} ({c_first})"
            rows.append({
                "First name": comp_name,
                "Last name": last,
                "Family": family,
                "Who Is": "Companion",
                "Side": side,
                "Sex": "",
                "Age": "Adult",
                "RSVP": rsvp,
            })

    # Write CSV
    headers = ["First name", "Last name", "Family", "Who Is", "Side", "Sex", "Age", "RSVP"]
    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Export complete: {OUTPUT_FILE.resolve()}")
    print(f"Total guests exported (with companions): {len(rows)}")


# -----------------------------
# Run
# -----------------------------
if __name__ == "__main__":
    export_guests()