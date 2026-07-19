# Wedding Guest Pipeline

A Python automation suite for managing wedding guest data and generating personalized PDF invitations with QR codes, calendar files, and digital check-in integration.

## What It Does

1. **Data Pipeline** — Uploads guest data from Notion CSV to Supabase with duplicate detection and unique access code generation
2. **Invitation Generator** — Renders personalized PDF invitations (2 pages: invitation + schedule) with QR codes and `.ics` calendar files
3. **Seating Export** — Exports guest data to CSV format for wedding seating planner apps
4. **CLI Menu** — Single entry point to run any task

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Database | Supabase (PostgreSQL) |
| PDF Engine | Playwright (headless Chromium) |
| QR Codes | Pillow + qrcode |
| Calendar | `.ics` generation + Google Calendar links |
| Templating | HTML/CSS with string replacement |
| CLI | `asyncio` + `tqdm` for concurrent batch processing |

## Quick Start

```bash
cd "Gerar Convites"
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your Supabase credentials
```

### CLI Menu

```bash
python main.py
```

```
========================================
  WEDDING GUEST PIPELINE
========================================

  [1] Upload guests from CSV to Supabase
  [2] View guest summary from Supabase
  [3] Generate PDF invitations
  [4] Export seating plan to CSV
  [5] Exit

========================================
```

### Individual Scripts

```bash
# Upload guests
python src/upload_guests.py

# Verify data
python src/read_guests.py

# Generate invitations (interactive filter: all / groom / bride)
python src/generate_invitations.py

# Export seating CSV
python src/export_seating.py
```

## Project Structure

```
wedding-guest-pipeline/
├── data/
│   └── notion_guests.csv          # Source guest list from Notion
├── src/
│   ├── __init__.py
│   ├── config.py                  # Centralized wedding config (date, location, paths)
│   ├── upload_guests.py           # CSV → Supabase uploader
│   ├── read_guests.py             # Guest summary and verification
│   ├── generate_invitations.py    # PDF generator with Playwright
│   ├── export_seating.py          # Seating planner CSV export
│   └── utils.py                   # QR codes, calendar links, .ics, name formatting
├── templates/
│   ├── convite.html               # Invitation HTML template (2 pages)
│   ├── css/
│   │   └── main.css               # Print stylesheet
│   └── images/                    # Logo, icons, background
│       ├── invite-background.png
│       ├── CF_Logo_convite.svg
│       ├── calendar.png
│       ├── church.png
│       └── glasses.png
├── main.py                        # CLI menu entry point
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Data Pipeline

### CSV Format

Export your Notion guest list to `data/notion_guests.csv`. Expected columns:

| Column | Required | Description |
|--------|----------|-------------|
| `Name` | Yes | Guest full name |
| `Host` | Yes | `Noivo`, `Noiva`, or `Casal` |
| `Categoria` | Yes | Filter: only `por enviar` rows are uploaded |
| `Nome Acompanhante` | No | Companion name |

### Environment Variables

Copy `.env.example` to `.env`:

```env
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-service-role-key
```

> **Security:** Use the `service_role` key for write access. The `anon` key is read-only due to RLS policies. Never commit `.env`.

### Features

- **Duplicate detection:** Checks CSV internally and against existing Supabase records
- **Unique codes:** 6-digit numeric access codes with collision avoidance
- **Filtered upload:** Only `Categoria = "por enviar"` rows
- **Safe confirmation:** Preview + confirm before upload
- **Staff ID:** Left null during upload, assigned at check-in

## Invitation Generator

### How It Works

1. Reads unprocessed guests from Supabase (`convite_gerado = false`)
2. Generates a transparent QR code per guest (payload: access code)
3. Creates an `.ics` calendar file per guest
4. Injects guest data into the HTML template via string replacement
5. Renders the HTML with Playwright (headless Chromium) to PDF
6. Marks guest as generated in Supabase

### Output Per Guest

```
convites/
└── {Guest_Name}_{Code}/
    ├── Convite_{Code}.html      # Rendered HTML
    ├── Convite_{Code}.pdf       # 2-page PDF invitation
    ├── qrcode.png               # Transparent QR code
    └── save-the-date.ics        # Calendar file
```

### PDF Layout

- **Page 1:** Invitation with couple names, verse, parents, guest name, date, QR code
- **Page 2:** Schedule with ceremony times, locations (Google Maps links), calendar download

### Template System

The generator uses a single HTML template (`templates/convite.html`) with CSS print styling. Template variables are replaced at runtime:

| Variable | Injected By |
|----------|-------------|
| `{{ css_path }}` | File URI to CSS |
| `{{ logo_path }}` | File URI to logo |
| `{{ nome_convidado }}` | Guest display name |
| `{{ qr_path }}` | File URI to generated QR |
| `{{ codigo_acesso }}` | 6-digit access code |
| `{{ calendar_icon_path }}` | File URI to calendar icon |
| `{{ church_icon_path }}` | File URI to church icon |
| `{{ party_icon_path }}` | File URI to party icon |

## Seating Export

Exports to `wedding_seating_export.csv` with columns for seating planner apps:

- First name / Last name
- Family grouping (detected by shared last names)
- Bride/Groom side
- RSVP status
- Companion rows

## Troubleshooting

| Issue | Fix |
|-------|-----|
| "Empty results" from Supabase | Check you are using `service_role` key, not `anon` |
| "Permission denied" | RLS blocks anon key. Use service_role |
| Env vars not loading | Kill terminal and reopen. Shell caches env vars |
| Fonts not loading in PDF | Ensure internet access for Google Fonts, or use local fonts |
| Background missing in PDF | Check `templates/images/invite-background.png` exists |

## License

MIT
