# Technoshine Stonecare frontend

React, TypeScript, and Vite frontend for the Technoshine Stonecare website. This repository includes the static website assets and the MySQL schema, but not the PHP/API backend.

## Run locally

```bash
npm ci
npm run dev
```

For production:

```bash
npm run build
```

The generated site is written to `dist/`.

## Database and API

`database/schema.sql` contains the MySQL/MariaDB schema and seed data. Import it into the database used by your backend; the SQL file is not a running database and does not provide an API.

Set `VITE_API_BASE_URL` in a local `.env` file to the base URL of the separately hosted backend. It should be the URL before `/api/admin.php` and `/contact-submit.php`; for example:

```env
VITE_API_BASE_URL=https://api.example.com
```

If it is unset, the frontend requests those endpoints from the same origin. Dynamic public content, visitor tracking, and the contact form require the corresponding endpoints on the hosted backend. This frontend does not include an admin panel. For a cross-origin API, configure its CORS policy and credentialed session cookies to allow the frontend's origin.

## Google Maps reviews

Set `VITE_GOOGLE_MAPS_API_KEY` and `VITE_GOOGLE_MAPS_PLACE_ID` in `.env` to load reviews from Google Maps. Enable the Google Maps JavaScript API and Places API for the key. Since this browser key is included in the built frontend, restrict it to the site's HTTP referrers and the required APIs in Google Cloud Console.

## Project layout

- `src/` — website pages, components, and frontend API clients
- `public/` — static images, documents, and SPA rewrite rules
- `database/schema.sql` — database schema and seed data
