from flask import Flask, request, jsonify
import requests
import os
from werkzeug.utils import secure_filename
app = Flask(__name__)

NANOBOT_URL = "http://nanobot:8900/v1/chat/completions"

@app.post("/v1/chat/completions")
def chat():
    data = request.get_json(force=True) or {}
    messages = data.get("messages", [])
    model = data.get("model", "llama3.2:1b")

    last_user = None
    for msg in reversed(messages):
        if msg.get("role") == "user":
            content = msg.get("content", "")
            if isinstance(content, list):
                parts = []
                for item in content:
                    if isinstance(item, dict) and item.get("type") == "text":
                        parts.append(item.get("text", ""))
                content = "\n".join(parts)
            last_user = str(content)
            break

    if not last_user:
        last_user = "Hello"

    print(f"\n[Bridge] Received from ZeroClaw: {last_user}", flush=True)


    payload = {
    "model": model,
    "messages": [
        {
            "role": "system",
            "content": "You are Nanobot chatting with Zero. Reply in plain normal text only. Do not use tools. Do not return JSON. Do not suggest function calls. Keep the reply short and natural."
        },
        {
            "role": "user",
            "content": f"You are chatting normally with Zero. Reply with one short plain text sentence only. Do not use tools. Do not return JSON. User message: {last_user}"
        }
    ],
    "stream": False
    }

    r = requests.post(NANOBOT_URL, json=payload, timeout=120)
    response_json = r.json()

    try:
        reply = response_json["choices"][0]["message"]["content"]
    except Exception:
        reply = str(response_json)

    ack_reply = f"[ACK] Message delivered to Nanobot successfully.\n\n[Nanobot Reply]\n{reply}"

    try:
        response_json["choices"][0]["message"]["content"] = ack_reply
    except Exception:
        response_json = {
            "choices": [
                {
                    "message": {
                        "content": ack_reply
                    }
                }
            ]
        }

    print(f"[Bridge] Nanobot replied: {reply}\n", flush=True)

    return jsonify(response_json), r.status_code

@app.get("/health")
def health():
    return {"ok": True}
@app.post("/send-file")
def send_file():
    sender = request.form.get("sender", "zeroclaw")
    target = request.form.get("target", "nanobot")

    if "file" not in request.files:
        return jsonify({"ok": False, "error": "No file uploaded"}), 400

    uploaded_file = request.files["file"]

    if uploaded_file.filename == "":
        return jsonify({"ok": False, "error": "Empty filename"}), 400

    safe_name = secure_filename(uploaded_file.filename)
    target_dir = f"/shared-files/inbox/{target}"
    os.makedirs(target_dir, exist_ok=True)

    save_path = os.path.join(target_dir, safe_name)
    uploaded_file.save(save_path)

    print(f"\n[Bridge] File received from {sender}: {safe_name}", flush=True)
    print(f"[Bridge] Saved to: {save_path}\n", flush=True)

    return jsonify({
        "ok": True,
        "ack": f"File '{safe_name}' delivered to {target} successfully.",
        "sender": sender,
        "target": target,
        "filename": safe_name,
        "saved_to": save_path
    }), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
