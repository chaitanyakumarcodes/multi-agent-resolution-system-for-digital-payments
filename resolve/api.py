from __future__ import annotations

from flask import Flask, jsonify, render_template, request

from resolve.graph import graph


app = Flask(__name__)

@app.get("/")
def index():
    return render_template("index.html")


@app.get("/health")
def health():
    return jsonify({"ok": True})


@app.post("/resolve")
def resolve():
    body = request.get_json(silent=True) or {}
    complaint = body.get("complaint")
    if not isinstance(complaint, str) or not complaint.strip():
        return jsonify({"error": "Missing required field: complaint"}), 400
    out = graph.invoke({"complaint": complaint})
    return jsonify(out)

