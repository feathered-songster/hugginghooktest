# import hashlib
# import hmac
# import json
# import os
# import sys
#
# import gradio as gr
# import spaces
# from fastapi import FastAPI, HTTPException, Request
#
# #app = FastAPI()
#
# events = []
#
#
# print("=== APP ENTRY POINT REACHED ===", flush=True)
# print("Python:", sys.version, flush=True)
# print("Arguments:", sys.argv, flush=True)
# print("Working directory:", os.getcwd(), flush=True)
#
#
# @app.get("/")
# def read_main():
#     return {"message": "This is your main app"}
#
#
# @app.post("/github-webhook")
# async def github_webhook(request: Request):
#
#     body = await request.body()
#
#     signature = request.headers.get("X-Hub-Signature-256")
#     delivery_id = request.headers.get("X-GitHub-Delivery")
#
#     secret = os.environ["GITHUB_WEBHOOK_SECRET"]
#
#     expected = "sha256=" + hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()
#
#     if not signature or not hmac.compare_digest(expected, signature):
#         raise HTTPException(403, "Invalid signature")
#
#     event_type = request.headers.get("X-GitHub-Event")
#     payload = json.loads(body)
#
#     events.append(
#         {
#             "delivery_id": delivery_id,
#             "event": event_type,
#             "action": payload.get("action"),
#             "repository": payload.get("repository", {}).get("full_name"),
#         }
#     )
#
#     print("Event received on hook")
#
#     return {"received": True}
#
#
# # ZeroGPU placeholder
# @spaces.GPU
# def zerogpu_placeholder():
#     return "ZeroGPU is working. No GPU computation was performed."
#
#
# # Gradio interface
# with gr.Blocks() as demo:
#     gr.Markdown("# FastAPI + Gradio Webhook Demo")
#
#     gr.Markdown("ZeroGPU runtime test")
#
#     button = gr.Button("Test ZeroGPU")
#     output = gr.Textbox()
#
#     button.click(fn=zerogpu_placeholder, inputs=[], outputs=output)
#
#
# # Mount Gradio onto FastAPI
# app = gr.mount_gradio_app(app, demo, path="/gradio")
#
#
# def zerogpu_startup():
#     """Register GPU functions with the ZeroGPU runtime."""
#     try:
#         from spaces.zero import startup
#     except ImportError:
#         return
#
#     startup()
#     print("ZeroGPU startup registration complete", flush=True)
#
#
# zerogpu_startup()



import hashlib
import hmac
import json
import os
import threading
import sys

import gradio as gr
import spaces
from fastapi import HTTPException, Request


events = []


print("=== APP ENTRY POINT REACHED ===", flush=True)
print("Python:", sys.version, flush=True)
print("Arguments:", sys.argv, flush=True)
print("Working directory:", os.getcwd(), flush=True)


# GitHub webhook handler
async def github_webhook(request: Request):
    body = await request.body()

    signature = request.headers.get("X-Hub-Signature-256")
    delivery_id = request.headers.get("X-GitHub-Delivery")

    secret = os.environ["GITHUB_WEBHOOK_SECRET"]

    expected = "sha256=" + hmac.new(
        secret.encode(),
        body,
        hashlib.sha256
    ).hexdigest()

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

    button.click(
        fn=zerogpu_placeholder,
        inputs=[],
        outputs=output
    )


# Launch Gradio as the primary application
demo.launch(
    server_name="0.0.0.0",
    server_port=7860,
    ssr_mode=False,
    prevent_thread_lock=True,
)


# Attach the GitHub webhook to Gradio's FastAPI application
demo.app.add_api_route(
    "/github-webhook",
    github_webhook,
    methods=["POST"],
)

print("Webhook route registered", flush=True)


# Keep the application process alive
threading.Event().wait()
