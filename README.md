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
VITE_GOOGLE_MAPS_API_KEY=your-browser-api-key
VITE_GOOGLE_MAPS_PLACE_ID=your-place-id
```

Use the values provided for the project. Botpress uses its public runtime URL and bot ID; never put a Botpress access token in a `VITE_*` variable. Restrict the browser API key by website referrer and enable the required Google Maps APIs. Do not commit `.env`. See [BOTPRESS.md](./BOTPRESS.md) for inquiry workflow setup.
6. Start the website:

```bash
npm run dev
```

Open the local URL shown in the terminal, usually `http://localhost:5173`.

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
