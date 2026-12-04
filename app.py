import asyncio
import hashlib
import hmac
import json
import os
import sys
import threading

import gradio as gr
import spaces
from fastapi import BackgroundTasks, HTTPException, Request

events = []

# Diagnostic counters (per application process)
# webhook_received_count = 0
processing_started_count = 0

# Protects counter updates
counter_lock = threading.Lock()

print("=== APP ENTRY POINT REACHED ===", flush=True)
print("Python:", sys.version, flush=True)
print("Arguments:", sys.argv, flush=True)
print("Working directory:", os.getcwd(), flush=True)


async def super_long_function(payload):
    print("Starting expensive processing...")
    global processing_started_count

    # Identify the event
    event_name = (
        payload.get("action")
        or payload.get("ref")
        or payload.get("release", {}).get("tag_name")
        or "unknown event"
    )

    with counter_lock:
        processing_started_count += 1
        current_count = processing_started_count

    await asyncio.sleep(30)

    print(f"Finished processing #{current_count}: {event_name}!")


# GitHub webhook handler
async def github_webhook(request: Request, background_tasks: BackgroundTasks):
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

    # Schedule the long-running function
    background_tasks.add_task(super_long_function, payload)

    print("Event received on hook", flush=True)

    return {"received": True}


# ZeroGPU test function
@spaces.GPU
def zerogpu_placeholder():
    return "ZeroGPU is working. No GPU computation was performed."


# Gradio interface
with gr.Blocks() as demo:
    gr.Markdown("# FastAPI + Gradio Webhook Demo")
    gr.Markdown("ZeroGPU runtime test")

    button = gr.Button("Test ZeroGPU")
    output = gr.Textbox()

    button.click(fn=zerogpu_placeholder, inputs=[], outputs=output)


# Launch Gradio and retrieve the actual running FastAPI application
app, local_url, share_url = demo.launch(
    server_name="0.0.0.0",
    server_port=7860,
    ssr_mode=False,
    prevent_thread_lock=True,
    app_kwargs={
        "docs_url": "/docs",
        "redoc_url": "/redoc",
    },
)

# Register the webhook on the actual application
app.add_api_route(
    "/github-webhook",
    github_webhook,
    methods=["POST"],
    status_code=202,
)

print("Actual app:", app)
print("Local URL:", local_url)
print("Webhook registered after launch")

print("Routes:")
for route in app.routes:
    print(
        getattr(route, "path", None),
        getattr(route, "methods", None),
    )

# Keep the process alive
threading.Event().wait()
