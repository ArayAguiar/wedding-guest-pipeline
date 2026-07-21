"""
upload_guests.py
Reads guest data from Notion CSV and uploads to Supabase.
Handles duplicate detection and generates unique access codes.
"""

import os
import csv
import random
import string
from pathlib import Path
from supabase import create_client, Client
from dotenv import load_dotenv

load_dotenv()

# ----------------------------
# CONFIGURATION
# ----------------------------
BASE_DIR = Path(__file__).resolve().parent
INPUT_CSV = BASE_DIR.parent / "data" / "notion_guests.csv"
OUTPUT_CSV = BASE_DIR.parent / "data" / "guests_for_upload.csv"

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

EVENT_ID = os.getenv("EVENT_ID")

# ----------------------------
# FUNCTIONS
# ----------------------------

def generate_unique_code(existing_codes: set, length: int = 6) -> str:
    """Generate a unique numeric access code."""
    while True:
        code = ''.join(random.choices(string.digits, k=length))
        if code not in existing_codes:
            existing_codes.add(code)
            return code


def get_existing_guests_from_supabase() -> set:
    """Fetch all existing guest names from Supabase to avoid duplicates."""
    print("Fetching existing guests from Supabase...")
    response = supabase.table("guests").select("nome").execute()

    if not response.data:
        print("No existing guests found.")
        return set()

    existing_names = {item["nome"].strip() for item in response.data if item.get("nome")}
    print(f"Found {len(existing_names)} existing guests in Supabase.")
    return existing_names


def get_existing_codes_from_supabase() -> set:
    """Fetch all existing access codes from Supabase so new codes never collide,
    even across separate script runs/batches."""
    response = supabase.table("guests").select("codigo_acesso").execute()
    if not response.data:
        return set()
    return {item["codigo_acesso"] for item in response.data if item.get("codigo_acesso")}


def process_csv():
    """Read Notion CSV, filter, and prepare for Supabase upload."""
    existing_names_supabase = get_existing_guests_from_supabase()
    existing_codes = get_existing_codes_from_supabase()  # seed with real DB codes
    seen_names = set()
    local_duplicates = []
    supabase_duplicates = []
    added_count = 0
    guests_to_upload = []

    with INPUT_CSV.open(newline="", encoding="utf-8") as infile, \
         OUTPUT_CSV.open("w", newline="", encoding="utf-8") as outfile:

        reader = csv.DictReader(infile)

        fieldnames = [
            "nome", 
            "acompanhante", 
            "mesa", 
            "codigo_acesso", 
            "check_in", 
            "staff_id", 
            "event_id", 
            "host"
        ]
        writer = csv.DictWriter(outfile, fieldnames=fieldnames)
        writer.writeheader()

        for row in reader:
            name = row.get("Name", "").strip()
            companion_name = row.get("Nome Acompanhante", "").strip()
            host = row.get("Host", "").strip() or "Noiva"
            category = row.get("Categoria", "").strip().lower()

            if not name:
                continue

            # Only upload guests marked as "to send"
            if category != "por enviar":
                continue

            # Skip local duplicates within the CSV
            if name in seen_names:
                local_duplicates.append(name)
                continue
            seen_names.add(name)

            # Skip guests already in Supabase
            if name in existing_names_supabase:
                supabase_duplicates.append(name)
                continue

            guest_data = {
                "nome": name,
                "acompanhante": companion_name,
                "mesa": None,
                "codigo_acesso": generate_unique_code(existing_codes),
                "check_in": False,
                "staff_id": None,
                "event_id": EVENT_ID,
                "host": host
            }

            guests_to_upload.append(guest_data)
            writer.writerow(guest_data)
            added_count += 1

    # Summary
    print("\n" + "=" * 50)
    print("CSV CONVERSION COMPLETE")
    print(f"Output file: {OUTPUT_CSV}")
    print("=" * 50)

    print(f"\nSummary:")
    print(f"  Guests added to CSV: {added_count}")
    print(f"  Duplicates in Notion CSV (skipped): {len(local_duplicates)}")
    print(f"  Duplicates already in Supabase (skipped): {len(supabase_duplicates)}")
    print(f"  Total processed from input: {added_count + len(local_duplicates) + len(supabase_duplicates)}")

    if local_duplicates:
        print("\nDuplicates found within Notion CSV:")
        for name in local_duplicates:
            print(f"  - {name}")

    if supabase_duplicates:
        print("\nGuests already exist in Supabase (skipped):")
        for name in supabase_duplicates:
            print(f"  - {name}")

    if not local_duplicates and not supabase_duplicates:
        print("\nNo duplicates found. Everything is clean!")

    # Upload to Supabase
    if guests_to_upload:
        print(f"\nGuests ready for upload to Supabase:")
        for g in guests_to_upload:
            print(f"  - {g['nome']} ({g['host']})")

        confirm = input("\nUpload these guests to Supabase? (y/n): ").strip().lower()
        if confirm != "y":
            print("Upload cancelled.")
            return

        print("\nUploading guests to Supabase...")
        for g in guests_to_upload:
            supabase.table("guests").insert(g).execute()

        print(f"\nSuccessfully uploaded {len(guests_to_upload)} guests to Supabase!")
    else:
        print("\nNo guests to upload.")


# ----------------------------
# MAIN
# ----------------------------
if __name__ == "__main__":
    process_csv()