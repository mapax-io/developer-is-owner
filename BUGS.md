# Bugs

Bugs in this repo, by the DIO bug method.

## BUG-001: Home page empty on Vercel

- **Date / reporter:** 2026-12-22, Noaman Faisal Bin
- **Where:** website home page (`assets/app.js`)
- **Steps to reproduce:** open the deployed site's home page on Vercel.
- **Expected / actual:** the home page shows the introduction / it shows "Not found, README.md: 404".
- **Cause:** Vercel's static hosting never serves a root `README.md` (Vercel's static builder lists it in `STATIC_EXCLUDED_FILES`), and the home page was rendered from it.
- **Class:** implementation bug in the site (the SDLC content is unchanged).
- **Fixed in:** commit #4, update U-004
