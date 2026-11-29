# Personal Brand OS

Anton's Sunday sitting for LinkedIn, X and Naimi Wisdom, as an installable web app (iPhone Home Screen, Mac Dock).

- App: `docs/` (GitHub Pages). Data and media live in Supabase behind Anton's login; nothing private is in this repo.
- Claude's side: `tools/pbos.py` (list, golist, set, update, delete, upload, import) through the `ingest` edge function. Its secret lives in `.env`, which is never committed.
