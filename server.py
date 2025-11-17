# server.py
from flask import Flask, request, jsonify, send_file, abort
import os
import uuid
import json

STORAGE_DIR = "storage"
METADATA = "metadata.json"

os.makedirs(STORAGE_DIR, exist_ok=True)
if not os.path.exists(METADATA):
    with open(METADATA, "w") as f:
        json.dump({}, f)

app = Flask(__name__)

def load_meta():
    with open(METADATA, "r") as f:
        return json.load(f)

def save_meta(m):
    with open(METADATA, "w") as f:
        json.dump(m, f, indent=2)

@app.route("/upload", methods=["POST"])
def upload():
    """
    Expects multipart/form-data:
      - 'file' : file blob (ciphertext)
      - 'filename' : original filename (string)
      - 'meta' : JSON string containing metadata (salt, nonce, tag lengths) if needed
    """
    if 'file' not in request.files or 'filename' not in request.form:
        return jsonify({"error": "missing file or filename"}), 400

    file = request.files['file']
    orig_name = request.form['filename']
    meta_json = request.form.get('meta', "{}")
    try:
        meta = json.loads(meta_json)
    except:
        meta = {}
    file_id = str(uuid.uuid4())
    saved_path = os.path.join(STORAGE_DIR, file_id + ".bin")
    file.save(saved_path)

    m = load_meta()
    m[file_id] = {
        "orig_name": orig_name,
        "stored_name": os.path.basename(saved_path),
        "meta": meta
    }
    save_meta(m)
    return jsonify({"status": "ok", "file_id": file_id}), 201

@app.route("/list", methods=["GET"])
def list_files():
    m = load_meta()
    # do not reveal metadata sensitive fields — only show file ids + original names
    files = [{"file_id": k, "orig_name": v["orig_name"]} for k, v in m.items()]
    return jsonify({"files": files})

@app.route("/download/<file_id>", methods=["GET"])
def download(file_id):
    m = load_meta()
    if file_id not in m:
        return abort(404)
    path = os.path.join(STORAGE_DIR, m[file_id]["stored_name"])
    if not os.path.exists(path):
        return abort(404)
    # Send the encrypted blob as-is. Client will decrypt.
    return send_file(path, as_attachment=True, download_name=m[file_id]["stored_name"])


@app.route("/delete/<file_id>", methods=["DELETE"])
def delete(file_id):
    m = load_meta()
    if file_id not in m:
        return abort(404)
    path = os.path.join(STORAGE_DIR, m[file_id]["stored_name"])
    if os.path.exists(path):
        os.remove(path)
    del m[file_id]
    save_meta(m)
    return jsonify({"status":"deleted"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
