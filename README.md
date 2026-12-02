# Technoshine Stonecare frontend

React, TypeScript, and Vite frontend for the Technoshine Stonecare website. This repository includes the static website assets and the MySQL schema, but not the PHP/API backend.

## Installation and running (OJT)

### Requirements

- Node.js 20.19+ or 22.12+ (npm is included with Node.js)
- Visual Studio Code (recommended)

### 1. Open the project

Open this folder in VS Code, then open a terminal at the project root (the folder containing `package.json`).

Check that Node.js and npm are installed:

```bash
node --version
npm --version
```

### 2. Install dependencies

```bash
npm ci
```

### 3. Configure local environment

Copy the example environment file:

```powershell
Copy-Item .env.example .env
```

Edit `.env` and add the real API URL, Google Maps browser key, and Google Maps Place ID provided for the project:

```env
VITE_API_BASE_URL=https://your-backend.example.com
VITE_GOOGLE_MAPS_API_KEY=your-restricted-browser-key
VITE_GOOGLE_MAPS_PLACE_ID=your-place-id
```

Keep `.env` private; do not commit real keys. The Google Maps key is used in the browser, so restrict it by website referrer and enable only the required Google Maps APIs. If these values are not configured, Google Maps reviews and API-backed website features will not load.

### 4. Start the development server

```bash
npm run dev
```

Open the local URL printed in the terminal (usually `http://localhost:5173`). To stop the server, press `Ctrl+C` in the terminal.

### 5. Check or build the project

```bash
npm run typecheck
npm run build
```

The production files are generated in `dist/`. To preview that build locally, run `npm run serve`.

## Database and API

`database/schema.sql` contains the MySQL/MariaDB schema and seed data. Import it into the database used by your backend; the SQL file is not a running database and does not provide an API.

This repository contains the frontend and SQL schema only; it does not include the PHP/API backend. The backend must be hosted separately and provide the endpoints under `/api/admin.php` and `/contact-submit.php`. If `VITE_API_BASE_URL` is unset, the frontend requests those endpoints from the same origin. For a cross-origin API, configure its CORS policy and credentialed session cookies to allow the frontend's origin. The frontend does not include an admin panel.

## Google Maps reviews

Set `VITE_GOOGLE_MAPS_API_KEY` and `VITE_GOOGLE_MAPS_PLACE_ID` in `.env` to load reviews from Google Maps. Enable the Google Maps JavaScript API and Places API for the key. Since this browser key is included in the built frontend, restrict it to the site's HTTP referrers and the required APIs in Google Cloud Console.

## Project layout

- `src/` — website pages, components, and frontend API clients
- `public/` — static images, documents, and SPA rewrite rules
- `database/schema.sql` — database schema and seed data
