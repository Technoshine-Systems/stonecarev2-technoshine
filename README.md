# Technoshine Stonecare

## Run App on localhost

1. Install Node.js 20.19+ or 22.12+.
2. Open this project folder in VS Code and open a terminal in the folder containing `package.json`.
3. Install dependencies:

```bash
npm ci
```

4. If you don't have a `.env.development.local` file yet, create one beside `package.json` from the example.

```powershell
Copy-Item .env.example .env.development.local
```

5. Set the backend origin in `.env.development.local`. Leave off `/api` because the frontend adds the route.

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

6. Start the PHP server in the separate `technoshine-api` project if it isn't already running. With XAMPP, run this command from the API folder.

```powershell
& "C:\xampp\php\php.exe" -S 127.0.0.1:8000 index.php
```

7. Start the frontend in a second terminal from this project folder.

```bash
npm run dev
```

Open the URL shown in the terminal, usually [http://localhost:5174](http://localhost:5174). Restart Vite after changing the environment file.

## Check the API connection

Open [Services](http://localhost:5174/services), open DevTools → Network → Fetch/XHR, and reload. The `services` request should return HTTP 200 with a JSON `data` array from [http://127.0.0.1:8000/api/public/services](http://127.0.0.1:8000/api/public/services).

- [api-url.ts](./src/lib/api-url.ts) reads `VITE_API_BASE_URL` and joins it with each request path.
- [public-api.ts](./src/lib/public-api.ts) fetches `/api/public/{resource}` and resolves uploaded images against the API origin.
- [public-content.ts](./src/lib/public-content.ts) loads services, service images, gallery images, social reels, and employees.

The development file stays local and does not affect production builds. For deployment, set `VITE_API_BASE_URL` at build time if the API runs on a different origin. Otherwise the frontend uses its own base path.

## Optional integrations

See [BOTPRESS.md](./BOTPRESS.md) for the public Botpress runtime URL, bot ID, and inquiry workflow. Never put access tokens in `VITE_*` variables.

For Google reviews, set `VITE_GOOGLE_MAPS_API_KEY` and restrict the browser key to your website referrers, including localhost during development. Enable Maps JavaScript API, Places API, Places API (New), and billing for the Google Cloud project that owns the key. The reviews page can find the place by `VITE_GOOGLE_MAPS_PLACE_QUERY`. Use `VITE_GOOGLE_MAPS_PLACE_ID` if multiple places share the business name.

## Folder Structure

```text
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
