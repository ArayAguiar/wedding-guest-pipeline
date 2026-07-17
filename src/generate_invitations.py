"""
generate_from_supabase.py
Generates personalized PDF wedding invitations with QR codes and calendar files.
Reads unprocessed guests from Supabase and marks them as generated when done.
"""

import asyncio
from pathlib import Path
from supabase import create_client, Client
from playwright.async_api import async_playwright
from tqdm.asyncio import tqdm
from dotenv import load_dotenv

from src.config import (
    SUPABASE_URL,
    SUPABASE_KEY,
    TEMPLATES_DIR,
    TEMPLATE_FILE,
    OUTPUT_DIR,
    CSS_FILE,
    LOGO_FILE,
    CALENDAR_ICON,
    CHURCH_ICON,
    PARTY_ICON,
    PDF_WIDTH,
    PDF_HEIGHT,
)
from src.utils import (
    safe_folder_name,
    to_file_uri,
    generate_calendar_link,
    generate_ics_content,
    generate_transparent_qr,
    format_guest_name,
)

load_dotenv()

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

OUTPUT_ROOT = OUTPUT_DIR
OUTPUT_ROOT.mkdir(exist_ok=True)

# ---------------- TEMPLATE SETUP ----------------
template_html = (
    TEMPLATE_FILE.read_text(encoding="utf-8")
    .replace("{{ css_path }}", to_file_uri(CSS_FILE))
    .replace("{{ logo_path }}", to_file_uri(LOGO_FILE))
    .replace("{{ calendar_icon_path }}", to_file_uri(CALENDAR_ICON))
    .replace("{{ church_icon_path }}", to_file_uri(CHURCH_ICON))
    .replace("{{ party_icon_path }}", to_file_uri(PARTY_ICON))
)

# ---------------- FUNCTIONS ----------------

async def generate_invitation(browser, guest):
    name = (guest.get("nome") or "").strip()
    companion = (guest.get("acompanhante") or "").strip()
    code = (guest.get("codigo_acesso") or "").strip()

    if not name or not code:
        return False, f"Invalid guest: {guest}"

    display_name = format_guest_name(name, companion)
    folder_name = f"{safe_folder_name(name)}_{code}"
    guest_dir = OUTPUT_ROOT / folder_name
    guest_dir.mkdir(parents=True, exist_ok=True)

    qr_file = guest_dir / "qrcode.png"
    generate_transparent_qr(code, qr_file)

    ics_file = guest_dir / "save-the-date.ics"
    ics_file.write_text(generate_ics_content(display_name), encoding="utf-8")

    html_content = (
        template_html.replace("{{ nome_convidado }}", display_name)
        .replace("{{ qr_path }}", to_file_uri(qr_file))
        .replace("{{ codigo_acesso }}", code)
        .replace("{{ calendar_link }}", generate_calendar_link(display_name))
    )

    html_file = guest_dir / f"Convite_{code}.html"
    html_file.write_text(html_content, encoding="utf-8")

    pdf_file = guest_dir / f"Convite_{code}.pdf"
    page = await browser.new_page()
    await page.set_viewport_size({"width": PDF_WIDTH, "height": PDF_HEIGHT})
    await page.goto(html_file.resolve().as_uri())
    await page.pdf(
        path=str(pdf_file),
        width=f"{PDF_WIDTH}px",
        height=f"{PDF_HEIGHT}px",
        print_background=True,
    )
    await page.close()

    # Update Supabase
    try:
        supabase.table("guests").update({"convite_gerado": True}).eq("codigo_acesso", code).execute()
    except Exception as e:
        print(f"Warning: failed to update convite_gerado for {display_name}: {e}")

    return True, f"Invitation generated: {display_name}"


async def generate_invitations():
    print("Fetching guests from Supabase...\n")

    filter_choice = input("Generate for (A) all, (B) groom only, (C) bride only? ").strip().lower()

    query = supabase.table("guests").select("*").eq("convite_gerado", False)
    if filter_choice == "b":
        query = query.eq("host", "Noivo")
    elif filter_choice == "c":
        query = query.eq("host", "Noiva")

    response = query.execute()
    guests = response.data or []

    if not guests:
        print("No guests found matching criteria.")
        return

    total = len(guests)
    generated = errors = 0

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        sem = asyncio.Semaphore(5)

        async def worker(guest):
            nonlocal generated, errors
            async with sem:
                try:
                    ok, msg = await generate_invitation(browser, guest)
                    tqdm.write(msg)
                    if ok:
                        generated += 1
                    else:
                        errors += 1
                except Exception as e:
                    tqdm.write(f"Error processing {guest.get('nome')}: {e}")
                    errors += 1

        await tqdm.gather(*[worker(g) for g in guests], desc="Generating invitations", unit="invite")
        await browser.close()

    print("\nFinal Summary")
    print(f"Total guests: {total}")
    print(f"Generated: {generated}")
    print(f"Errors: {errors}")
    print("=" * 50)


if __name__ == "__main__":
    asyncio.run(generate_invitations())