# Wedding Guest Data Pipeline

Uploads guest data from Notion CSV to Supabase. Generates unique access codes, detects duplicates, and provides summary reports.

## Quick Start

```bash
cd "Gerar Convites"
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your Supabase credentials
python src/upload_guests.py
python src/read_guests.py
```

## Project Structure

```
wedding-guest-pipeline/
├── data/
│   └── notion_guests.csv          # Guest list exported from Notion
├── src/
│   ├── __init__.py
│   ├── upload_guests.py           # CSV → Supabase uploader
│   └── read_guests.py             # Guest summary and verification
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## CSV Format

Export your Notion guest list to `data/notion_guests.csv`. Expected columns:

| Column | Required | Description |
|--------|----------|-------------|
| `Name` | Yes | Guest full name |
| `Host` | Yes | `"Noivo"`, `"Noiva"`, or `"Casal"` |
| `Categoria` | Yes | Filter: only `"por enviar"` rows are uploaded |
| `Nome Acompanhante` | No | Companion name (stored in database) |

## Environment Variables

Copy `.env.example` to `.env` and fill in:

```env
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-service-role-key
EVENT_ID=your-event-uuid        # Optional: links guests to an event
```

> **Note:** Use the `service_role` key for write access. The `anon` key is read-only due to RLS policies.

## Scripts

| Script | Purpose |
|--------|---------|
| `src/upload_guests.py` | Read CSV, filter, generate codes, upload to Supabase |
| `src/read_guests.py` | Read back from Supabase, show summary and duplicates |

## Workflow

1. Export guest list from Notion to `data/notion_guests.csv`
2. Run `src/upload_guests.py` — it will preview, ask for confirmation, then upload
3. Run `src/read_guests.py` to verify data and check for duplicates

## Features

- **Duplicate detection:** Checks both within the CSV and against existing Supabase records
- **Unique codes:** Generates 6-digit numeric access codes with collision avoidance
- **Filtered upload:** Only uploads guests with `Categoria = "por enviar"`
- **Safe confirmation:** Shows preview and asks before uploading
- **Staff ID handling:** Left null during upload, assigned at check-in

## Troubleshooting

| Issue | Fix |
|-------|-----|
| "Empty results" from Supabase | Check you are using `service_role` key, not `anon` |
| "Permission denied" | RLS blocks anon key. Use service_role or create a server route |
| Env vars not loading | Kill terminal and reopen. Shell caches env vars |
| CSV not found | Ensure file is at `data/notion_guests.csv` |

## License

MIT
