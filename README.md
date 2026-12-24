# desk2app + FastAPI example

Send iPhone push notifications that open the right page, and ask for Face ID approval, from FastAPI. Plain HTTP with httpx, no SDK needed.

[desk2app](https://desk2app.com) opens your web app full screen on iPhone and delivers push notifications that deep-link into it. No native app, no APNs certificates, no App Store review for your app.

Full guide: **[Send iPhone push notifications with FastAPI](https://desk2app.com/docs/send-with-fastapi)**

**Before you start:** create a free account at [desk2app.com](https://desk2app.com/signup), add your app's https URL as a portal, verify the domain and create a server key. Install [desk2app](https://apps.apple.com/app/desk2app/id6843775882) on your iPhone.

## Run it

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export DESK2APP_API_KEY=d2a_proj_...
uvicorn main:app --reload
```

Then:

```bash
curl -X POST localhost:8000/desk2app/pair
curl -X POST localhost:8000/orders -H 'content-type: application/json' \
  -d '{"id":1042,"ownerId":"demo-user","total":"1,250","customer":"Acme BV"}'
curl -X POST localhost:8000/quotes/Q-2041/send
```

## What's inside

- `main.py`: everything in one file, including `verify_webhook()` (HMAC-SHA256 over `<t>.<raw body>`, constant-time compare, 5-minute replay window).

| Endpoint | What it does |
|---|---|
| `POST /desk2app/pair` | One-time link and code so the logged-in user can connect their iPhone |
| `POST /orders` | Sends a push that opens `/orders/<id>` on your domain |
| `POST /quotes/{quote_id}/send` | Asks for approval: Approve or Reject with Face ID on the phone |
| `POST /desk2app/webhook` | Receives the decision and verifies the `desk2app-signature` header |

## Notes

- The API key is a server secret. Never put it in frontend code or commit it.
- `userId` is your own user id. Use the same id for the pairing link and for notifications.
- `deepLink` must be a path on your verified domain.
- Set the webhook URL in your [dashboard](https://desk2app.com/dashboard) under **Approval webhook** and store the secret as `DESK2APP_WEBHOOK_SECRET`. Without a webhook, read the decision with `GET /v1/approvals/<id>`.

## Questions people ask

- [Human-in-the-loop approval for LangGraph](https://desk2app.com/answers/langgraph-human-in-the-loop-phone)
- [Stop an AI agent from sending email without approval](https://desk2app.com/answers/stop-ai-agent-sending-emails-without-approval)
- [Approve an AI agent's actions from your phone](https://desk2app.com/answers/approve-ai-agent-actions-from-phone)

## Links

- Step-by-step guide: https://desk2app.com/docs/send-with-fastapi
- Other frameworks: [Next.js](https://desk2app.com/docs/send-with-nextjs) · [Express](https://desk2app.com/docs/send-with-express) · [FastAPI](https://desk2app.com/docs/send-with-fastapi)
- [Quickstart](https://desk2app.com/docs/quickstart) · [MCP server](https://desk2app.com/docs/mcp) · [API reference](https://desk2app.com/openapi.json)

MIT licensed. desk2app is made by [DIGEO](https://desk2app.com/about).
