"""
read_guests.py
Reads and summarizes guest data from Supabase.
Shows totals by host, companion status, check-in count, and duplicate detection.
"""

import os
from collections import Counter, defaultdict
from dotenv import load_dotenv
from supabase import create_client, Client

# -----------------------------
# Configuration          
# -----------------------------
load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    print("Error: SUPABASE_URL or SUPABASE_KEY not found in .env file")
    exit()

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)


# -----------------------------
# Summary function
# -----------------------------
def guests_summary():
    print("Fetching guests summary...\n")
    response = supabase.table("guests").select("*").execute()

    if not response.data:
        print("No guests found or an error occurred.")
        if response.error:
            print("Error:", response.error)
        return

    guests = response.data

    total = len(guests)
    from_bride = sum(1 for g in guests if g.get("host", "").lower() == "noiva")
    from_groom = sum(1 for g in guests if g.get("host", "").lower() == "noivo")

    with_companion = sum(1 for g in guests if g.get("acompanhante"))
    alone = total - with_companion

    checked_in = sum(1 for g in guests if str(g.get("check_in")).lower() == "true")

    # Total guests including companions
    total_with_companions = total + with_companion

    print("Guests Summary")
    print("-" * 30)
    print(f"Registered guests (main entries): {total}")
    print(f"Guests with companion: {with_companion}")
    print(f"Guests going alone: {alone}")
    print(f"From Bride (Noiva): {from_bride}")
    print(f"From Groom (Noivo): {from_groom}")
    print(f"Checked in: {checked_in}")
    print("-" * 30)
    print(f"Total attendees (guests + companions): {total_with_companions}")
    print("-" * 30)

    # Guests per host
    guests_per_host(guests)

    # Check duplicates
    check_duplicates(guests)


# -----------------------------
# Guests per host breakdown
# -----------------------------
def guests_per_host(guests):
    print("\nGuests per Host")
    print("-" * 30)

    host_data = defaultdict(lambda: {"guests": 0, "companions": 0})

    for g in guests:
        host = g.get("host", "Unknown").strip().lower() or "Unknown"
        host_data[host]["guests"] += 1
        if g.get("acompanhante"):
            host_data[host]["companions"] += 1

    total_hosts = 0
    for host, data in host_data.items():
        subtotal = data["guests"] + data["companions"]
        total_hosts += subtotal
        print(f"{host}: {data['guests']} main guests + {data['companions']} companions = {subtotal} total")

    print("-" * 30)
    print(f"Total across all hosts: {total_hosts}\n")


# -----------------------------
# Duplicate Check
# -----------------------------
def check_duplicates(guests):
    print("\nChecking for duplicates...\n")

    name_field = [g.get("nome", "").strip().lower() for g in guests]
    code_field = [g.get("codigo_acesso", "").strip().lower() for g in guests if g.get("codigo_acesso")]

    name_counts = Counter(name_field)
    code_counts = Counter(code_field)

    dup_names = [n for n, count in name_counts.items() if count > 1 and n]
    dup_codes = [c for c, count in code_counts.items() if count > 1 and c]

    if not dup_names and not dup_codes:
        print("No duplicates found. All good!")
        return

    if dup_names:
        print("Duplicate names found:")
        for name in dup_names:
            dups = [g for g in guests if g.get("nome", "").strip().lower() == name]
            for g in dups:
                print(f" - {g.get('nome')} | Host: {g.get('host')} | Access code: {g.get('codigo_acesso')}")

    if dup_codes:
        print("\nDuplicate access codes found:")
        for code in dup_codes:
            dups = [g for g in guests if g.get("codigo_acesso", "").strip().lower() == code]
            for g in dups:
                print(f" - {g.get('nome')} | Code: {g.get('codigo_acesso')} | Host: {g.get('host')}")


# -----------------------------
# Main
# -----------------------------
if __name__ == "__main__":
    guests_summary()