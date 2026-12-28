# Technoshine Stonecare

## Run App on localhost

1. Install Node.js 20.19+ or 22.12+.
2. Open this project folder in VS Code and open a terminal in the folder containing `package.json`.
3. Install dependencies:

```bash
npm ci
```

4. Create your local environment file:

```powershell
Copy-Item .env.example .env
```

5. In `.env`, enter the actual backend URL, Botpress connection values, Google Maps API key, and Place ID:

```env
VITE_API_BASE_URL=https://your-backend.example.com
VITE_BOTPRESS_BASE_URL=https://your-botpress-runtime.example.com
VITE_BOTPRESS_BOT_ID=your-public-bot-id
5. In `.env`, use the local PHP server URL and enter your Google Maps API key and Place ID:

```env
VITE_API_BASE_URL=http://localhost:8000
VITE_GOOGLE_MAPS_API_KEY=your-browser-api-key
VITE_GOOGLE_MAPS_PLACE_ID=
VITE_GOOGLE_MAPS_PLACE_QUERY=Technoshine
```

Use the values provided for the project. Botpress uses its public runtime URL and bot ID; never put a Botpress access token in a `VITE_*` variable. Restrict the browser API key by website referrer and enable the required Google Maps APIs. Do not commit `.env`. See [BOTPRESS.md](./BOTPRESS.md) for inquiry workflow setup.
6. Start the website:
Enable Maps JavaScript API, Places API, Places API (New), and billing for the Google Cloud project that owns the browser API key. Restrict the key to your website referrers (including localhost for local development). The reviews page can find the place by the `VITE_GOOGLE_MAPS_PLACE_QUERY` text; use an exact Place ID instead if multiple places share the business name.

6. If `technosh_data` already exists and has your data, do not re-import the schema. Otherwise, import `database/schema.sql` into phpMyAdmin to create the initial database. The local PHP connection defaults to XAMPP's `127.0.0.1`, MySQL user `root`, and an empty password. If your MySQL credentials differ, set `DB_HOST`, `DB_NAME`, `DB_USER`, and `DB_PASS` in the environment used to start PHP.
7. Start the PHP server from the project folder (adjust the XAMPP path if needed):

```powershell
& "C:\xampp\php\php.exe" -S localhost:8000
```

Verify the database connection at `http://localhost:8000/api/health.php`; a successful response is `{"ok":true,"database":"connected"}`.
The Company Reels section loads only published rows from `social_reels` (`is_published = 1`). Start this PHP server before opening the website; if the API is unavailable, the page will not show hardcoded fallback reels.

8. Start the website in a second terminal:

```bash
npm run dev
```

Open the local URL shown in the terminal, usually `http://localhost:5173`.

The API reads and writes the existing `social_reels` table; it does not create, drop, or seed that table at runtime. To give OJT users your existing data, export `technosh_data` from phpMyAdmin and have each person import that SQL export into their own local MySQL server. `localhost` on their computer will not connect to your computer.

## Folder Structure

```text
database/
  schema.sql
public/
  images/
  videos/
  logo/
src/
  components/
  hooks/
  lib/
  pages/
scripts/
index.html
package.json
vite.config.ts
```
