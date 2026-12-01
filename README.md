# C4C AED QR Initiative

A Compassion 4 Compressions project. A QR code beside each campus building entrance opens a mobile web page with three actions: **Call 9-1-1**, **Find an AED** and **Call Campus Security**. No app or login is needed.

> **Status: research prototype.** All AED locations, routes and map coordinates are **fictional**. Emergency functions run in **simulation mode**, so no calls are placed and no one is notified. This is not an approved emergency service. Do not change the simulation settings until institutional approval, verified AED data, clinical review and operational testing are complete.

## What's in this repository

| Path | What it is |
|---|---|
| `public/index.html` | The page people reach by scanning a QR sign. One self-contained file: HTML, CSS, JavaScript and the demo data. |
| `admin/index.html` | Admin portal for editing campuses, buildings, QR signs, AEDs and routes. It checks the data and exports JSON. |
| `data/demo-data.json` | The demo dataset, the same as the one embedded in `public/index.html`. |
| `signs/make_sign.py` | Generates the printable QR sign (PDF) with ReportLab. |
| `signs/c4c-qr-sign-A-1.pdf` | Sign mock-up. Page 1 links to the private demo; page 2 shows the final design pointing to `aed.compassion4compressions.org/q/A-1`. |

## Run it locally

No build step and no dependencies are needed for the web pages.

```bash
cd public
python3 -m http.server 8000
# open http://localhost:8000/?location=A-1
```

The page finds the QR sign from the URL. It accepts `?location=A-1`, `/q/A-1` (if the host rewrites that path to `index.html`) or `#A-1`. An unknown ID shows a safe "Unknown QR sign" state. The 911 and security screens still work in that state.

To test the hours logic at a set time, add `&at=2026-12-01T23:30:00-07:00` to the URL, or use the demo-only time selector on the Find an AED screen.

## How the public page works

**Data model.** One JSON object holds `campuses`, `buildings`, `qrLocations`, `aeds` and `routes`. Each route links one QR sign to one AED and carries its own distance, map path and walking directions.

**Safety rules built into the logic:**
- An AED is recommended from a sign **only if a route record exists** for that pair. There is no automatic guessing.
- AEDs marked `out_of_service`, or closed at the current time in the campus time zone, are skipped. The page says which ones were skipped and why.
- AEDs with no verification date, or one older than 30 days, are shown with a visible warning rather than hidden.
- "Can't access this AED?" steps down to the next nearest AED (second, then third).
- If the data is missing or unreadable, the page fails safe: no recommendations, and the call options remain.

**Calling.** Two settings in the data control calling: `"dataMode"` (`demo` or `production`) and `"liveCalling"` (`true` or `false`).
- Live calling only works with **both** `"liveCalling": true` and `"dataMode": "production"`. When live, the buttons open the phone keypad (`tel:911`, or the campus security number) and the person still presses Call. The page then shows the location to read to the dispatcher.
- In demo mode, no keypad is opened.
- The campus security button only dials if `securityPhone` is set for the campus. Use only a verified number.

## Admin portal

`admin/index.html` gives editing forms with validation. It catches things like invalid hours, routes pointing to missing signs or AEDs, signs with fewer than three routes, and unverified records. **Production** mode applies strict checks.

**Important for developers:** the portal's sign-in, shared database and change history currently use the **Claude artifact runtime** (`window.claude.use("db")` and `window.claude.use("user")`). Access is enforced by claude.ai sharing roles: Editors can write, Viewers can only read. **Outside Claude those APIs don't exist**, so the portal falls back to a local draft stored in the browser and JSON export. To run it independently, replace that layer with a real backend. See the roadmap below.

## Suggested next steps for a developer

In order of priority:

1. **Hosting.** Host the public page as a static site at `aed.compassion4compressions.org` (for example Netlify, Vercel, Cloudflare Pages or GitHub Pages). Rewrite `/q/*` to `index.html` and use HTTPS only.
2. **Separate data from code.** Load `data/*.json` with `fetch()` instead of the embedded `<script id="c4c-data">` block. The embedded copy is a working offline fallback, so keep it if possible.
3. **Backend and real accounts.** Use a backend with authentication and row-level permissions (for example Supabase or Firebase). Use per-person accounts and roles (C4C admin, campus admin, AED maintenance, security read-only), an audit log, and later university single sign-on. The public page needs a public, read-only feed of published data only.
4. **Offline resilience.** Use a service worker so the page and last-known data still load with poor signal.
5. **Per-building floor plans.** The SVG floor plan and the "you are here" marker are currently drawn in the HTML. Move them into the data so each building has its own plan.
6. **Overnight and multiple access windows.** The admin form supports one window per AED and no hours past midnight. The data format already allows a list of windows.
7. **Anonymous usage logging** for simulated usability testing (scan time, time to reach the AED, fallback use). Collect no personal data. Check research ethics requirements first.

Keep these out of scope until the pilot is approved: live AED tracking, push alerts, automatic security dispatch and any automatic routing algorithm.

## Design notes

- Mobile-first, single column, large tap targets. It supports light and dark mode and respects reduced-motion settings.
- Uses the Figtree font (Google Fonts) and falls back to system fonts.
- Colours: 911 red, AED green (the international AED sign colour) and security blue are reserved for the three actions. C4C brand styling should stay secondary to emergency usability.

## Contact

Compassion 4 Compressions: *Because anyone can save a life.*
