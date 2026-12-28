# Botpress chat setup

The website's existing React chat widget connects to the configured Botpress Edge
runtime without mounting Botpress's separate bubble UI. The widget layout and
styles remain in `src/components/AIWidget.tsx`.

The runtime URL and public bot ID are configured in `.env`:

```env
VITE_BOTPRESS_BASE_URL=https://vdk-viber-runtime-prod.bot.botpress.host
VITE_BOTPRESS_BOT_ID=ecc1df30-8785-46fd-ac3d-01a1a26985f1
```

These are public connection values. Do not add a Botpress access token or other
secret to frontend environment variables. The widget loads the Edge client from
`/edge/webchat.js` and reads the published Webchat configuration from the bot's
`/edge/bots/{botId}/config` endpoint. Navigation tracking is disabled; Botpress
still receives basic browser, device, and timezone context with chat messages.

## Inquiry workflow contract

Configure Botpress to respond with one of these markers when the visitor should
complete the existing in-widget form:

- `[[TECHNOSHINE_QUOTE]]` for a quotation request
- `[[TECHNOSHINE_INQUIRY]]` for a general inquiry

The widget strips the marker from the displayed response and opens the matching
form. On submit, it sends a chat message beginning with `TECHNOSHINE_INQUIRY:`
followed by JSON containing `name`, `email`, `phone`, `service`, `details`,
`consent`, and `is_quote`. Configure a Botpress workflow to parse that
message, store or route the inquiry to the Technoshine team, and acknowledge the
request. The widget does not itself persist or notify the team about submitted
inquiries.

Message feedback is sent to Botpress using the Edge conversation feedback method.
Visitor messages and inquiry details are processed by the configured Botpress
runtime. Set an appropriate retention policy in Botpress and keep the website
privacy policy aligned with the actual Botpress account and workflow settings.
