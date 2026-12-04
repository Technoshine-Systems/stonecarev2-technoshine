# Connect the assistant to the Technoshine website

The website's React widget sends requests to this Python service. Product knowledge
is loaded from `Database/knowledge.json`; curated service answers are in
`Database/service_knowledge.json` and are searched alongside the product knowledge.
Inquiries and chat records are stored as JSONL files under `Database/data/`. This
does not use the website's MySQL schema.

Service descriptions should stay grounded in the published site copy. Edit
`service_knowledge.json` to add or update those answers; the product knowledge
builder does not overwrite that file.

## Local development

Run the assistant from the repository root in one PowerShell window:

```powershell
$env:LOCAL_LLM_ENABLED = "false"
$env:ALLOWED_ORIGIN = "http://localhost:5173"
python assistant-service\server.py
```

With the local model disabled, answers come from the approved knowledge text. In a
second window run `npm run dev`. Vite proxies `/assistant-api` requests to the Python
service on port 8000, so no browser CORS setup is needed in development.

To use Ollama locally, install it, pull the model specified by
`assistant-service/.env.example`, then run the service without setting
`LOCAL_LLM_ENABLED` to `false`.

## Production

Build the website with `VITE_ASSISTANT_API_URL` set to the HTTPS origin where the
assistant service is hosted, for example `https://assistant.example.com`. If the
service is reverse-proxied on the website's own origin, leave this variable blank
and route `/api/*` and `/web/*` to the Python service.

Set `ALLOWED_ORIGIN` on the Python service to the exact HTTPS website origin(s),
comma-separated. Put the service behind HTTPS and a trusted reverse proxy, use a
persistent disk for `assistant-service/Database/data/`, configure SMTP or a lead
webhook, and protect the admin stats token. Never expose SMTP credentials or the
admin token as `VITE_*` frontend variables.

Set and communicate a suitable retention period for stored conversations and
inquiries in the privacy notice before launch.

The React chat widget is mounted once in the app shell. Do not also embed the
standalone `web/widget.js`, or visitors will see two launchers.
