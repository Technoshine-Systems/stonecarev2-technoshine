# Technoshine AI Assistant (chat widget)

A floating chat widget you add to the Technoshine website with **one line**, plus the small server behind it.
It answers visitor questions about Technoshine products from approved product data, recommends products,
helps verify authenticity, collects quotation requests and inquiries, and hands off to a human when it
doesn't know.

There is no landing page in this project: the widget goes on your existing website.

## Quick start

```bash
cd "AI Assistant"
cp .env.example .env          # optional settings, see below
python3 server.py             # http://localhost:8000
python3 tests/test_assistant.py   # 46 end-to-end tests
```

Python 3.9+ only, no packages to install.

## Add it to your website

Put this before `</body>` on every page where the chat should appear:

```html
<script src="https://YOUR-ASSISTANT-HOST/web/widget.js" data-api="https://YOUR-ASSISTANT-HOST" defer></script>
```

Optional attributes: `data-color="#B85A14"` (brand colour), `data-privacy-url="https://..."` (default is the
privacy page served with the widget, `/web/privacy.html`).

Because your website and the assistant server are on different addresses, tell the server which website(s) may
use it, in `.env` (comma-separated):

```
ALLOWED_ORIGIN=https://www.technoshineph.com,https://technoshineph.com
```

On pages whose address is `/product/help/<product>`, the assistant knows which product the visitor is viewing,
so "How do I use this?" is answered for that product.

## Folder structure

| Path | Purpose |
|---|---|
| `web/` | The widget: `widget.js`, `widget.css`, and a standalone `privacy.html` |
| `API/` | Conversation logic (`assistant.py`) and inquiry validation/submission (`inquiry.py`) |
| `Connection/` | `llm.py` (local AI engine), `notifier.py` (email / webhook / CRM lead delivery) |
| `Database/` | No database, just JSON: `knowledge.json` (answers), `product_data.py` (product facts), `build_knowledge.py` (generates the JSON), `store.py` (saves chats and inquiries to files) |
| `server.py` | HTTP server: widget files, chat API, rate limiting, security headers |
| `tests/` | End-to-end tests |

## Product knowledge

All product facts live in **`Database/product_data.py`**. After changing it:

```bash
python3 Database/build_knowledge.py     # regenerates Database/knowledge.json
# then restart server.py
```

Product links in answers point to `https://www.technoshineph.com/product/help/<product>`. Prices, phone number,
business hours, where to buy and completed projects are not in the data, so the assistant does not state them:
price questions go to the quotation form, anything else it can't answer goes to "Talk to our team".

## Data (JSON files, no database)

The knowledge base is `Database/knowledge.json`. Edit it and the assistant picks up the change by itself
(no restart needed).

What the assistant records is saved as plain text files in `Database/data/`, one JSON record per line:

| File | Contents |
|---|---|
| `inquiries.jsonl` | **Your leads**: quotation requests and inquiries (name, contact, product, details) |
| `conversations.jsonl` | Every visitor message and assistant reply |
| `feedback.jsonl` | Helpful / not helpful ratings |
| `events.jsonl` | Chat opened (for the usage numbers) |

Open them in any text editor, or send them to a spreadsheet. Back them up by copying the `Database/data/` folder.
Use `DATA_DIR` in `.env` to keep them somewhere else. The folder is created automatically and is never served to
website visitors.

Fine for a company website. If conversations grow into the hundreds of thousands, or several servers need to share
the data, that is the point to move to a real database.

## AI engine (local, no outside API)

The assistant uses an AI model running on **your own machine or server**. No conversation data is sent to
any outside AI service.

```bash
# 1. Install Ollama from https://ollama.com
# 2. Download a model (about 2 GB; a normal PC/server is enough, GPU optional)
ollama pull llama3.2:3b
# 3. Start the assistant. Ollama listens on http://localhost:11434 by default
python3 server.py
```

The startup line says whether the model was found; `GET /api/health` shows it any time. Other local servers
(llama.cpp, LM Studio, vLLM): set `LOCAL_LLM_API=openai` and `LOCAL_LLM_URL` (see `.env.example`).

- The top matching knowledge entries are given to the model, which phrases the reply. It must answer only from
  them, otherwise it answers `[UNSURE]`, which hands the visitor to a human.
- If the model isn't running, is too slow, or errors, the assistant answers with the approved knowledge-base text,
  so the chat never goes down.
- `llama3.2:3b` is a good small default. Larger models (`qwen2.5:7b`, `llama3.1:8b`) follow the "approved info
  only" rule better but need more RAM and are slower on CPU. Change `LOCAL_LLM_MODEL` and restart.

## Before launch

1. **Review the privacy notice** (`web/privacy.html`) against the data privacy rules that apply to you (e.g. the
   Philippine Data Privacy Act) and add a retention period for stored conversations.
2. **Configure lead delivery** in `.env` (SMTP and/or `LEAD_WEBHOOK_URL`) so each inquiry is emailed to your team.
   Until then, check `Database/data/inquiries.jsonl` for new leads.
3. **Set `ALLOWED_ORIGIN`** to your website address(es), and run the server behind HTTPS (nginx/Caddy), passing
   `X-Forwarded-For` so rate limiting sees real visitor addresses.

## Analytics

```bash
curl -H "Authorization: Bearer $ADMIN_TOKEN" http://localhost:8000/api/admin/stats
```

Returns chat opens, conversations, answered vs. unanswered questions, inquiries, quotation requests, conversion
rate, satisfaction, top questions and the unanswered questions list (use it to improve the knowledge base),
calculated from the JSON files.
Set `ADMIN_TOKEN` in `.env`; the endpoint is disabled when it is empty.
