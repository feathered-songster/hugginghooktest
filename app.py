import hashlib
import hmac
import json
import os

import gradio as gr
from fastapi import FastAPI, HTTPException, Request

app = FastAPI()

events = []

io = gr.Interface(lambda x: "Hello, " + x + "!", "textbox", "textbox")
app = gr.mount_gradio_app(app, io, path="/gradio")


@app.get("/")
def read_main():
    return {"message": "This is your main app"}


@app.post("/github-webhook")
async def github_webhook(request: Request):

    body = await request.body()

    signature = request.headers.get("X-Hub-Signature-256")
    delivery_id = request.headers.get("X-GitHub-Delivery")

    secret = os.environ["GITHUB_WEBHOOK_SECRET"]

    expected = "sha256=" + hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()

    if not signature or not hmac.compare_digest(expected, signature):
        raise HTTPException(403, "Invalid signature")

    event_type = request.headers.get("X-GitHub-Event")
    payload = json.loads(body)

    events.append(
        {
            "delivery_id": delivery_id,
            "event": event_type,
            "action": payload.get("action"),
            "repository": payload.get("repository", {}).get("full_name"),
        }
    )

    print("Event received on hook")

    return {"received": True}
