import hashlib, hmac, json, os, time

import httpx
from fastapi import FastAPI, HTTPException, Request

API = os.environ.get("DESK2APP_API_URL", "https://desk2app.digeo.nl")
KEY = os.environ["DESK2APP_API_KEY"]  # server-side only
d2a = httpx.AsyncClient(base_url=API, headers={"Authorization": f"Bearer {KEY}"}, timeout=10)

app = FastAPI()

async def call(path: str, payload: dict) -> dict:
    r = await d2a.post(path, json=payload)
    if r.is_error:
        raise HTTPException(502, r.json().get("error", {}).get("code", "desk2app_error"))
    return r.json()

def current_user():  # replace with your own auth; desk2app only needs a stable user id
    return {"id": "demo-user", "name": "Demo user"}

@app.post("/desk2app/pair")
async def pair():
    user = current_user()  # your own auth
    return await call("/v1/pairing-tokens", {"userId": user["id"], "displayName": user["name"]})

@app.post("/orders")
async def create_order(order: dict):
    # save the order in your database first
    await call("/v1/notifications", {
        "userId": order["ownerId"],
        "title": f"New order #{order['id']}",
        "body": f"€{order['total']} from {order['customer']}",
        "deepLink": f"/orders/{order['id']}",
        "dedupeKey": f"order-{order['id']}",
    })
    return {"ok": True}

@app.post("/quotes/{quote_id}/send")
async def send_quote(quote_id: str):
    approval = await call("/v1/approvals", {
        "userId": current_user()["id"],
        "title": f"Send quote {quote_id}?",
        "body": "€1,250 excl. VAT to Acme BV",
        "deepLink": f"/quotes/{quote_id}",
    })
    return {"approvalId": approval["id"]}

def verify_webhook(raw: bytes, header: str, secret: str, tolerance: int = 300) -> dict:
    parts = dict(p.strip().split("=", 1) for p in header.split(",") if "=" in p)
    t, v1 = int(parts.get("t", 0)), parts.get("v1", "")
    if not t or abs(time.time() - t) > tolerance:
        raise ValueError("stale or missing timestamp")
    expected = hmac.new(secret.encode(), f"{t}.".encode() + raw, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, v1):
        raise ValueError("bad signature")
    return json.loads(raw)

@app.post("/desk2app/webhook")
async def webhook(request: Request):
    raw = await request.body()  # the raw body, not request.json()
    try:
        event = verify_webhook(raw, request.headers.get("desk2app-signature", ""), os.environ["DESK2APP_WEBHOOK_SECRET"])
    except ValueError:
        raise HTTPException(400, "Invalid signature")
    if event["type"] == "approval.decided" and event["data"]["decision"] == "approve":
        print("approved", event["data"]["approvalId"], flush=True)  # send the quote
    return {"ok": True}
