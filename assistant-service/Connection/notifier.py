"""Lead delivery: sends new inquiries to the company contact channel.

Channels (all optional, configure in .env):
  - SMTP email   : SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASS, LEAD_EMAIL_TO, LEAD_EMAIL_FROM
  - Webhook/CRM  : LEAD_WEBHOOK_URL (JSON POST; works with Zapier, Make, HubSpot/Odoo webhooks, Slack, etc.)
Every inquiry is also saved in Database/data/inquiries.jsonl, so nothing is lost if neither is configured.
"""
import json
import os
import smtplib
import urllib.request
from email.message import EmailMessage


def _format(lead):
    kind = "QUOTATION REQUEST" if lead["is_quote"] else "Inquiry"
    return (
        f"New website {kind} (#{lead['id']})\n\n"
        f"Name:    {lead['name']}\n"
        f"Email:   {lead.get('email') or '-'}\n"
        f"Phone:   {lead.get('phone') or '-'}\n"
        f"Service: {lead.get('service') or '-'}\n\n"
        f"Details:\n{lead['details']}\n"
    )


def _send_email(lead):
    msg = EmailMessage()
    msg["Subject"] = f"[Technoshine AI] {'Quotation request' if lead['is_quote'] else 'Inquiry'} from {lead['name']}"
    msg["From"] = os.environ.get("LEAD_EMAIL_FROM", os.environ["SMTP_USER"])
    msg["To"] = os.environ["LEAD_EMAIL_TO"]
    if lead.get("email"):
        msg["Reply-To"] = lead["email"]
    msg.set_content(_format(lead))
    port = int(os.environ.get("SMTP_PORT", "587"))
    with smtplib.SMTP(os.environ["SMTP_HOST"], port, timeout=15) as s:
        s.starttls()
        s.login(os.environ["SMTP_USER"], os.environ["SMTP_PASS"])
        s.send_message(msg)


def _send_webhook(lead):
    req = urllib.request.Request(
        os.environ["LEAD_WEBHOOK_URL"],
        data=json.dumps({"text": _format(lead), "lead": lead}).encode(),
        headers={"content-type": "application/json"},
    )
    urllib.request.urlopen(req, timeout=15).read()


def notify(lead):
    """Try every configured channel. Returns True if at least one delivered."""
    delivered = False
    if os.environ.get("SMTP_HOST") and os.environ.get("LEAD_EMAIL_TO") and os.environ.get("SMTP_USER"):
        try:
            _send_email(lead)
            delivered = True
        except Exception as exc:  # noqa: BLE001 - never fail the visitor's request over delivery
            print(f"[notifier] email failed: {exc}")
    if os.environ.get("LEAD_WEBHOOK_URL"):
        try:
            _send_webhook(lead)
            delivered = True
        except Exception as exc:  # noqa: BLE001
            print(f"[notifier] webhook failed: {exc}")
    if not delivered:
        print(f"[notifier] inquiry #{lead['id']} saved to Database/data/inquiries.jsonl (no email/webhook configured)")
    return delivered
